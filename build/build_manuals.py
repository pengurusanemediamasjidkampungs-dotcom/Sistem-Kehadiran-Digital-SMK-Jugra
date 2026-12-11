#!/usr/bin/env python3
"""
Jana 6 Manual Pengguna e-Hadir SMK Jugra (HTML sumber dalam ../manuals-src/,
PDF dalam folder FINAL) daripada satu sumber kandungan di sini.

Jalankan:  python3 build/build_manuals.py
Memerlukan: google-chrome (headless print-to-PDF).
"""
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
FINAL = BUILD.parent
SRC = FINAL / "manuals-src"
SRC.mkdir(exist_ok=True)

CSS = """
:root{--navy:#0f2537;--blue:#1e3a8a;--gold:#d97706;--ink:#17202a;--mut:#5b6b7a;--line:#cbd5e1;--bg:#f4f6f8;--ok:#15803d;--warn:#d97706;--err:#dc2626;--info:#2563eb;--idle:#3f3f3f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:14.5px;line-height:1.55}
.page{max-width:960px;margin:0 auto;padding:26px 16px 60px}
code,.mono{font-family:ui-monospace,Menlo,Consolas,monospace}
.cover{background:linear-gradient(150deg,var(--navy),var(--blue) 62%,#1d4ed8);color:#fff;padding:38px 32px 30px;border-bottom:8px solid var(--gold)}
.cover .kicker{letter-spacing:.16em;text-transform:uppercase;color:#fcd34d;font-size:11.5px;font-weight:700}
.cover h1{font-size:36px;line-height:1.1;margin:8px 0}
.cover p{color:#dbeafe;margin:0;max-width:660px}
  .school-logo{display:inline-block;background:#fff;border-radius:10px;padding:8px;margin-bottom:12px}
  .school-logo img{height:92px;width:auto;display:block}
.pills{display:flex;flex-wrap:wrap;gap:7px;margin-top:18px}
.pill{border:1px solid rgba(255,255,255,.45);border-radius:999px;padding:4px 10px;font-size:11.5px;font-family:ui-monospace,monospace}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:16px 0;box-shadow:0 1px 3px rgba(15,37,55,.06)}
h2{font-size:22px;color:var(--navy);margin:4px 0 4px}
h2 .no{display:inline-grid;place-items:center;min-width:34px;height:34px;padding:0 6px;border-radius:9px;background:var(--navy);color:#fcd34d;font-size:16px;margin-right:7px;vertical-align:middle}
h3{font-size:16px;color:var(--navy);margin:16px 0 5px}
.lead{color:var(--mut);margin-top:0}
.flow{display:flex;flex-wrap:wrap;gap:14px;margin:12px 0}
.step{flex:1 1 150px;background:#eff6ff;border:1.5px solid #bfdbfe;border-radius:12px;padding:9px 11px;position:relative}
.step b{display:block;color:var(--navy);font-size:12.5px;margin-bottom:2px}
.step span{font-size:12px;color:#334155}
.step:not(:last-child)::after{content:"➔";position:absolute;right:-19px;top:40%;z-index:2;background:var(--gold);color:#fff;width:23px;height:23px;border-radius:50%;display:grid;place-items:center;font-size:11px}
table{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0}
th{background:var(--navy);color:#fff;text-align:left;padding:8px 9px;font-size:11.5px;text-transform:uppercase}
td{border-bottom:1px solid var(--line);padding:8px 9px;vertical-align:top}
tr:nth-child(even) td{background:#f8fafc}
.bdg{display:inline-block;padding:1px 7px;border-radius:999px;font-size:11px;font-weight:800;border:1.5px solid;white-space:nowrap}
.b-ok{color:var(--ok);border-color:var(--ok)}.b-warn{color:var(--warn);border-color:var(--warn)}.b-err{color:var(--err);border-color:var(--err)}.b-info{color:var(--info);border-color:var(--info)}.b-idle{color:var(--idle);border-color:var(--idle)}
.dot{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;border:1px solid #999;vertical-align:middle}
.d-ok{background:#22c55e}.d-warn{background:#f59e0b}.d-err{background:#ef4444}.d-idle{background:#262626}
.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:11px;margin:11px 0}
.minicard{border:1.5px solid var(--line);border-radius:12px;padding:11px;background:#fff}
.minicard .nm{font-size:11px;text-transform:uppercase;color:var(--mut);display:block;font-weight:700}
.minicard .metric{font-family:ui-monospace,monospace;font-weight:800;font-size:15px;color:var(--navy);margin:3px 0}
.minicard p{margin:0;font-size:12.5px;color:var(--mut)}
.phones{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:12px 0}
@media(max-width:700px){.phones{grid-template-columns:1fr}}
.phone{border:3px solid #1f2937;border-radius:24px;padding:11px;background:#fff}
.phone .bar{background:var(--navy);color:#fff;border-radius:9px;padding:7px 10px;font-size:12px;font-weight:700;margin-bottom:8px}
.phone .row{display:flex;justify-content:space-between;gap:8px;padding:7px 5px;border-bottom:1px dashed var(--line);font-size:12.5px}
.clockmock{text-align:center;border:1.5px solid var(--line);border-radius:12px;padding:10px;margin-bottom:9px;background:#f8fafc}
.clockmock .t{font-family:ui-monospace,monospace;font-size:28px;font-weight:800;color:var(--navy)}
.cal7{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;font-size:11px;text-align:center}
.cal7 div{padding:5px 0;border:1px solid #e2e8f0;border-radius:5px}
.cal7 .hd{border:0;color:var(--mut);font-weight:700}
.cal7 .today{background:var(--navy);color:#fcd34d;font-weight:800}
.cal7 .dotok::after{content:"";display:block;width:6px;height:6px;border-radius:50%;background:var(--ok);margin:2px auto 0}
.btn{display:inline-block;background:var(--navy);color:#fff;border-radius:8px;padding:6px 11px;font-size:12px;font-weight:700;margin-top:8px}
.btn.alt{background:#e5e7eb;color:#111}
.timeline{border-left:4px solid var(--gold);margin:12px 0 12px 8px;padding-left:17px}
.timeline div{position:relative;padding:5px 0 10px}
.timeline div::before{content:"";position:absolute;left:-26px;top:11px;width:13px;height:13px;border-radius:50%;background:var(--gold);border:2px solid #fff;box-shadow:0 0 0 1.5px var(--gold)}
.timeline b{color:var(--navy)}
.check{list-style:none;padding:0;margin:8px 0}
.check li{padding:7px 10px 7px 12px;border:1px solid var(--line);border-radius:10px;margin-bottom:6px;background:#fff;font-size:13.5px}
.check li::before{content:"☐ ";font-size:16px;color:var(--gold);font-weight:800}
.warnbox{background:#fffbeb;border:1.5px solid #f59e0b;border-radius:12px;padding:12px 15px;margin:12px 0;font-size:13.5px}
.errbox{background:#fef2f2;border:1.5px solid #f87171;border-radius:12px;padding:12px 15px;margin:12px 0;font-size:13.5px}
.okbox{background:#f0fdf4;border:1.5px solid #4ade80;border-radius:12px;padding:12px 15px;margin:12px 0;font-size:13.5px}
.infobox{background:#eff6ff;border:1.5px solid #93c5fd;border-radius:12px;padding:12px 15px;margin:12px 0;font-size:13.5px}
.small{font-size:12px;color:var(--mut)}
.arch{width:100%;height:auto;display:block}
@media print{body{background:#fff}.page{max-width:none;padding:0}.card{box-shadow:none;break-inside:avoid}section{break-inside:avoid-page}@page{margin:13mm 11mm}}
"""


def render(blocks):
    out = []
    for b in blocks:
        k = b[0]
        if k == "h2":
            out.append(f'<section class="card"><h2><span class="no">{b[1]}</span>{b[2]}</h2>')
            if len(b) > 3 and b[3]:
                out.append(f'<p class="lead">{b[3]}</p>')
            # section stays open until ("end",)
        elif k == "end":
            out.append("</section>")
        elif k == "h3":
            out.append(f"<h3>{b[1]}</h3>")
        elif k == "p":
            out.append(f"<p>{b[1]}</p>")
        elif k == "flow":
            steps = "".join(f'<div class="step"><b>{t}</b><span>{d}</span></div>' for t, d in b[1])
            out.append(f'<div class="flow">{steps}</div>')
        elif k == "table":
            heads = "".join(f"<th>{h}</th>" for h in b[1])
            rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in b[2])
            out.append(f"<table><tr>{heads}</tr>{rows}</table>")
        elif k == "check":
            out.append('<ul class="check">' + "".join(f"<li>{x}</li>" for x in b[1]) + "</ul>")
        elif k == "warn":
            out.append(f'<div class="warnbox">{b[1]}</div>')
        elif k == "err":
            out.append(f'<div class="errbox">{b[1]}</div>')
        elif k == "ok":
            out.append(f'<div class="okbox">{b[1]}</div>')
        elif k == "info":
            out.append(f'<div class="infobox">{b[1]}</div>')
        elif k == "timeline":
            out.append('<div class="timeline">' + "".join(f"<div><b>{t}</b> — {d}</div>" for t, d in b[1]) + "</div>")
        elif k == "cards":
            out.append('<div class="grid3">' + "".join(
                f'<div class="minicard"><span class="nm">{n}</span><div class="metric">{m}</div><p>{d}</p></div>'
                for n, m, d in b[1]) + "</div>")
        elif k == "phones":
            out.append('<div class="phones">' + b[1] + "</div>")
        elif k == "raw":
            out.append(b[1])
        else:
            raise ValueError(k)
    return "\n".join(out)


def cover(title, subtitle, pills):
    p = "".join(f'<span class="pill">{x}</span>' for x in pills)
    return (f'<div class="cover"><div><span class="school-logo"><img src="../LOGO_SMK_JUGRA.JPG" alt="Logo rasmi SMK Jugra"></span></div><div class="kicker">SMK Jugra · BEA1066 · Manual Pengguna</div>'
            f"<h1>{title}</h1><p>{subtitle}</p><div class=\"pills\">{p}</div></div>")


def page(title, cov, blocks):
    return f"""<!DOCTYPE html>
<html lang="ms"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title><link rel="icon" type="image/jpeg" href="../LOGO_SMK_JUGRA.JPG"><style>{CSS}</style></head>
<body><div class="page">{cov}
{render(blocks)}
<p class="small">e-Hadir SMK Jugra (BEA1066) · Data induk 3 Nov 2026 (116 Guru + 14 AKP) · Paparan masa 12-jam AM/PM; data storan/CSV kekal HH:mm 24-jam · Fungsi lokasi &amp; pengimbasan wajah ditanda <b>belum dilaksanakan</b> di mana berkenaan.</p>
</div>
<script>
(function(){{var M=['Januari','Februari','Mac','April','Mei','Jun','Julai','Ogos','September','Oktober','November','Disember'];
var HD=['Is','Se','Ra','Kh','Ju','Sa','Ah'],DAYS=['Ahad','Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu'];
function p2(n){{return String(n).padStart(2,'0')}}
function tick(){{var d=new Date(),h=d.getHours(),t=p2(h%12||12)+':'+p2(d.getMinutes())+':'+p2(d.getSeconds())+' '+(h>=12?'PM':'AM');
var c=document.getElementById('mock-clock');if(c)c.textContent=t;
var e=document.getElementById('mock-clock2');if(e)e.textContent=t;
var dt=document.getElementById('mock-date');if(dt)dt.textContent=DAYS[d.getDay()]+', '+d.getDate()+' '+M[d.getMonth()]+' '+d.getFullYear();}}
tick();setInterval(tick,1000);
document.querySelectorAll('.mock-cal').forEach(function(cal){{var now=new Date(),y=now.getFullYear(),m=now.getMonth();
var t=cal.parentElement.querySelector('.mock-cal-title');if(t)t.textContent=M[m]+' '+y;
var html=HD.map(function(x){{return '<div class="hd">'+x+'</div>'}}).join('');
var f=new Date(y,m,1),s=new Date(y,m,1-((f.getDay()+6)%7));
for(var i=0;i<42;i++){{var d=new Date(s.getFullYear(),s.getMonth(),s.getDate()+i);
var cl=(d.getDate()===now.getDate()&&d.getMonth()===m)?'today':'',dot=(d.getDate()%4===0&&d.getMonth()===m)?' dotok':'';
html+='<div class="'+cl+dot+'">'+d.getDate()+'</div>';}}cal.innerHTML=html;}});
}})();
</script></body></html>"""


PHONE_INSTALL_ANDROID = """
<div class="phone"><div class="bar">ANDROID · CHROME — Pasang PWA</div>
<div class="row"><span>1. Buka pautan HTTPS dalam Chrome</span><b>›</b></div>
<div class="row"><span>2. Ketik menu <b>⋮</b> kanan atas</span><b>⋮</b></div>
<div class="row"><span>3. Pilih <b>Install app</b> / <b>Add to Home screen</b></span><b>＋</b></div>
<div class="row"><span>4. Ketik <b>Install</b> — ikon “e-Hadir Jugra” di skrin utama</span><span class="bdg b-ok">SELESAI</span></div></div>"""
PHONE_INSTALL_IOS = """
<div class="phone"><div class="bar">IPHONE · SAFARI — Tambah ke Skrin Utama</div>
<div class="row"><span>1. Buka pautan dalam Safari</span><b>›</b></div>
<div class="row"><span>2. Ketik <b>Share ↑</b></span><b>↑</b></div>
<div class="row"><span>3. Pilih <b>Add to Home Screen → Add</b></span><b>＋</b></div>
<div class="row"><span>4. Buka app daripada ikon selepas itu</span><span class="bdg b-ok">SELESAI</span></div></div>"""
PHONE_TERMINAL = """
<div class="phone"><div class="bar">PORTAL STAFF — Terminal &amp; Takwim</div>
<div class="clockmock"><div class="t" id="mock-clock">--:--:--</div>
<div id="mock-date" style="font-size:12px;color:var(--mut)">Memuatkan tarikh…</div>
<div class="mono" style="font-size:11px;margin-top:4px">POLISI: MASUK <b>07:30 AM</b> · KELUAR <b>02:30 PM</b> (ikut sesi)</div></div>
<div class="row"><span><b>DAFTAR MASUK</b> — semasa tiba</span><span class="bdg b-ok">Hadir/Lewat auto</span></div>
<div class="row"><span><b>DAFTAR KELUAR</b> — semasa pulang</span><span class="bdg b-info">Punch-out</span></div>
<div class="mock-cal-title" style="text-align:center;font-weight:800;color:var(--navy);margin:10px 0 6px">—</div>
<div class="cal7 mock-cal"></div>
<p class="small">■ Hari ini · titik hijau Hadir · kuning Lewat · biru Cuti/Urusan. Klik tarikh untuk butiran hari itu.</p></div>"""


def common_install(note=""):
    return [
        ("h3", "Pasang PWA daripada pautan WhatsApp"),
        ("flow", [("1 · Terima pautan", "Pautan <b>HTTPS</b> sistem daripada AKP/Pentadbir melalui WhatsApp."),
                  ("2 · Buka dalam pelayar", "Jika dibuka dalam WhatsApp, pilih <b>Buka dalam Chrome/Safari</b> dahulu."),
                  ("3 · Install app", "Android: ⋮ → Install app. iPhone: Share → Add to Home Screen."),
                  ("4 · Guna ikon", "Buka “e-Hadir Jugra” daripada skrin utama setiap hari — pautan WhatsApp tidak perlu disimpan semula.")]),
        ("phones", PHONE_INSTALL_ANDROID + PHONE_INSTALL_IOS),
        ("warn", "<b>⚠️ Pautan <code>127.0.0.1:8000</code> hanya untuk ujian di PC (`start.bat`).</b> Telefon lain tidak boleh memasang PWA daripadanya — kegunaan rasmi memerlukan URL HTTPS sekolah." + note),
    ]


def common_login():
    return [
        ("h3", "Log masuk: ID bukan kata laluan"),
        ("p", "Setiap warga mempunyai <b>ID unik</b> — Guru <code>G001–G116</code>, AKP <code>A001–A014</code> — tetapi ID bukan kata laluan dan tidak digunakan untuk log masuk rasmi."),
        ("table", ["Mod", "Cara masuk", "Keselamatan"],
         [["<b>Rasmi (GAS + Google OAuth)</b>", "Tekan log masuk Google → pilih <b>Gmail yang dipetakan pentadbir kepada ID anda</b> → portal terbuka ikut peranan (<code>teacher/admin/developer</code>). Kata laluan Gmail diurus Google (+2FA), bukan disimpan sistem.", "Selamat untuk rekod rasmi. Token Google tamat ≈1 jam sesi — log masuk semula bila diminta."],
          ["<b>Ujian tempatan sahaja</b> (`start.bat`)", "Buka Ruang Kerja → pilih nama/ID sendiri daripada senarai. Tiada password.", "Sesiapa boleh memilih ID sesiapa. Data hanya pada peranti itu — <b>bukan rekod rasmi</b>."],
          ["<b>Pautan QR poster</b> <code>?id=G014&amp;t=…</code>", "ID terpilih automatik dan token poster disemak. Tetap perlu log masuk Gmail dalam mod rasmi.", "QR ialah kemudahan pra-pilih, bukan bukti identiti."]]),
        ("warn", "<b>Kata laluan:</b> pentadbir tidak menetapkan atau menyimpan kata laluan Google sesiapa. Staf mengurus password + 2-Step Verification sendiri di <code>myaccount.google.com/security</code>. Jangan kongsi password melalui WhatsApp."),
    ]


def common_statuses(detail=False):
    rows = [
        ["<span class='bdg b-ok'>Hadir</span>", "Masuk sebelum/sama waktu sesi, atau disahkan pentadbir.", "—" if not detail else "Jika manual: sebab pengesahan."],
        ["<span class='bdg b-warn'>Lewat</span>", "Masuk selepas waktu sesi (PG 07:30 AM; PTG ikut CMS).", "Sebab kelewatan jika dinyatakan."],
        ["<span class='bdg b-info'>Urusan Rasmi / Kursus / Bengkel</span>", "Di luar sekolah kerana arahan rasmi/mesyuarat/kursus.", "Tempat, penganjur, rujukan surat."],
        ["<span class='bdg b-info'>CRK / Cuti Sakit (MC)</span>", "Cuti rehat khas / cuti sakit yang diluluskan.", "Kelulusan &amp; tempoh."],
        ["<span class='bdg b-info'>Cuti Bersebab</span>", "Tidak hadir kerana sebab yang diluluskan pentadbir (kecemasan dsb.).", "Sebab + pegawai meluluskan."],
        ["<span class='bdg b-err'>Tidak Hadir (Tidak Bersebab)</span>", "Tanpa makluman/sebab selepas cubaan menghubungi mengikut proses sekolah. <b>Hanya pentadbir</b> menanda ini.", "Masa/kaedah cubaan hubungi + tindakan susulan."],
        ["<span class='bdg b-err'>Belum Direkod</span>", "Belum ada rekod pada tarikh itu — status sementara untuk disusuli, bukan hukuman muktamad.", "Selesaikan hari yang sama."],
    ]
    return [("h3", "Maksud status kehadiran"), ("table", ["Status", "Maksud", "Catatan"], rows)]


def common_fail_whatsapp(who="Pengetua"):
    return [
        ("h3", "Jika gagal punch / sistem gagal berfungsi: WhatsApp Pengetua (interim)"),
        ("p", "Selagi pengesanan wajah belum diintegrasikan, pengganti kepada pengesahan automatik ialah pengesahan manusia: <b>staf wajib WhatsApp/hubungi Pengetua pada masa kejadian</b> — bukan menunggu hujung hari, dan bukan mengesahkan diri sendiri."),
        ("flow", [("1 · WhatsApp Pengetua serta-merta", "“Saya [Nama], ID [Gxxx], sesi [PG/PTG]. Masa cuba punch: […]. Sebab: [GPS/sistem gagal — sertakan tangkap layar]. Mohon pengesahan kehadiran.”"),
                  ("2 · Tunggu balasan sahkan", "Mesej sahaja belum dikira hadir; perlu balasan pengesahan Pengetua."),
                  ("3 · Pentadbir rekodkan", "Pengetua/AKP merekod dalam Monitor melalui <b>UBAH</b> dengan catatan <code>[Disahkan Pengetua via WhatsApp &lt;masa&gt; — sebab]</code>."),
                  ("4 · Status kekal jujur", "Tanpa balasan: kekal Belum Direkod/Perlu Semakan dan disusuli AKP.")]),
        ("info", "Staf yang berjaya punch Lewat melalui sistem yang berfungsi <b>tidak perlu</b> WhatsApp semata-mata kerana berstatus Lewat. Aturan ini untuk kegagalan punch/pengesahan — termasuk lewat merekod <b>kerana sistem gagal</b>."),
    ]


def common_trouble():
    return [
        ("h3", "Masalah lazim &amp; tindakan pertama"),
        ("table", ["Gejala", "Tindakan"],
         [["Log masuk Google diminta semula", "Normal — token tamat ≈1 jam sesi. Log masuk semula dengan Gmail berdaftar yang sama."],
          ["“Gmail tidak berdaftar / akses ditolak”", "Email belum dipetakan kepada ID anda. Minta AKP/Pentadbir semak Direktori Gmail (tab 02), kemudian log masuk semula."],
          ["PWA tidak boleh dipasang", "Guna pautan HTTPS (bukan 127.0.0.1 dari telefon lain) dan pelayar Chrome/Safari. iPhone: Share → Add to Home Screen secara manual."],
          ["Punch masuk/keluar gagal, sistem ralat", "Tangkap layar mesej ralat + WhatsApp Pengetua (interim) dan maklumkan AKP. Jangan cuba berulang tanpa catat masa."],
          ["Rekod tidak muncul pada Admin", "Semak sama ada mod GAS aktif dan anda telah log masuk Gmail betul. Jika masih gagal, lapor melalui borang masalah portal."],
          ["Tukar telefon", "Pasang semula PWA dan log masuk Gmail sama (mod rasmi). Rekod rasmi kekal dalam Google Sheets."]]),
    ]


def common_notyet():
    return [("warn", "<b>Belum dilaksanakan (pelan, bukan fungsi semasa):</b> pengesanan lokasi/geofence, selfie/pengimbasan wajah, dan auto punch-out (pelan: tamat sesi + 1 jam). Jangan anggap sistem semasa mengesahkan kedudukan fizikal — pengesahan interim ialah log masuk Gmail + pengesahan Pengetua melalui WhatsApp apabila punch gagal. Rujuk <code>plan-integrasi-pengesanan-lokasi.md</code> dan <code>plan-integrasi-pengimbasan-wajah.md</code>.")]


# ---------------------------------------------------------------- Umum
def manual_umum():
    b = []
    b += [("h2", "◈", "Satu pautan, tiga ruang kerja", "Dokumen ini untuk semua warga SMK Jugra — panduan ringkas bersama sebelum menggunakan manual khusus peranan anda."),
          ("flow", [("Telefon warga", "PWA · Chrome/Safari · Daftar Masuk/Keluar"),
                    ("Hos HTTPS", "index.html + Service Worker + manifest"),
                    ("Apps Script", "Code.gs · sahkan token Google · RBAC"),
                    ("Google Sheets", "Users · Attendance · CMS_Config · TelemetryLogs")]),
          ("table", ["Ruang kerja", "Siapa", "Fungsi utama"],
           [["<b>01 Staff/Guru</b>", "Semua guru &amp; AKP (peranan <code>teacher</code>)", "Buletin CMS · Terminal AM/PM · Status khas · Takwim · Log peribadi · Lapor masalah ke Dev"],
            ["<b>02 Pentadbir/AKP</b>", "Pentadbir &amp; AKP berkuasa (peranan <code>admin</code>)", "Pemantauan 130 warga · Direktori Gmail · CMS &amp; poster QR · Lapor insiden"],
            ["<b>03 Dev</b>", "Pembangunan/IT (peranan <code>developer</code>)", "General Dashboard · Section Admin &amp; Staff · Telemetri · Code.gs · Diagnostik"]]),
          ("end",)]
    b += common_install()
    b += [("h2", "→", "Manual khusus mengikut peranan anda", "Gunakan satu manual ini mengikut jawatan/peranan sistem anda. Jika anda mempunyai lebih daripada satu peranan (cth. guru yang juga pentadbir), baca manual Guru dan Pentadbir."),
          ("table", ["Manual anda", "Sesuai untuk"],
           [["<b>Guru-…pdf</b>", "Guru G001–G116 — rutin kehadiran mengikut sesi PG/PTG/PPKI, status khas kursus/mesyuarat."],
            ["<b>Staff-…pdf</b>", "Semua pengguna Portal Staff — asas aplikasi, takwim, log peribadi dan penyelesaian masalah harian."],
            ["<b>AKP-…pdf</b>", "Anggota kumpulan sokongan A001–A014 — kehadiran sendiri dan sokongan pemantauan/direktori di bawah pentadbir."],
            ["<b>Pentadbir-…pdf</b>", "Pengetua &amp; PK (G001–G006, A006) — pemantauan, klasifikasi, CMS, poster QR dan pengesahan WhatsApp."],
            ["<b>Developer-…pdf</b>", "Pembangunan &amp; IT — seni bina, backend, deployment, telemetri, diagnostik dan pelan integrasi. <b>Paling terperinci.</b>"]]),
          ("end",)]
    b += common_login()
    b += [("h2", "◷", "Jam 12-jam AM/PM, takwim &amp; status", "Perkara yang sama dilihat semua pengguna."),
          ("p", "Jam masa nyata menggunakan format <b>12-jam AM/PM</b> (cth. <code>07:30:15 AM</code>, <code>02:30:00 PM</code>) dengan tarikh penuh Bahasa Melayu (<i>Jumaat, 11 Disember 2026</i>). <b>Takwim</b> membolehkan anda menyemak bulan semasa, menavigasi bulan lepas/depan dan melihat status pada setiap tarikh. Data yang disimpan kekal <code>HH:mm</code> 24-jam untuk pengiraan lewat dan keserasian CSV."),
          ("phones", PHONE_TERMINAL), ("end",)]
    b += common_statuses()
    b += common_fail_whatsapp()
    b += common_trouble()
    b += [("h2", "⚑", "Kesediaan &amp; perkara yang belum siap", ""),
          ("table", ["Tahap", "Status"],
           [["Ujian tempatan (`start.bat`)", "<b>Sedia</b> — mod tempatan pada satu PC/peranti."],
            ["Rasmi 130 warga via WhatsApp", "Perlukan: hos HTTPS + GAS dideploy + OAuth + Gmail 130 diisi + waktu PTG disahkan."],
            ["Lokasi / selfie / auto punch-out", "<b>Belum dilaksanakan</b> — pelan sahaja (lihat <code>plan-integrasi-*.md</code>)."]]),
          ("end",)]
    b += common_notyet()
    return b


# ---------------------------------------------------------------- Guru
def manual_guru():
    b = []
    b += [("h2", "G", "Profil anda — Guru SMK Jugra", "116 guru (G001–G116). ID anda diberikan pentadbir dan dipetakan kepada Gmail anda dalam Direktori Gmail."),
          ("table", ["Sesi anda", "Bilangan guru", "Polisi masa (contoh semasa)"],
           [["PG (sesi pagi)", "75", "Masuk <b>07:30 AM</b> · Pulang <b>02:30 PM</b>"],
            ["PTG (sesi petang)", "41", "Masuk/Pulang ikut CMS PTG — kini lalai <b>12:30 PM–06:30 PM</b>, <b>sahkan dengan pentadbir</b>"],
            ["PPKI", "12 (kesemuanya sesi PG)", "Flag PPKI dalam sesi PG — ikut masa PG"]]),
          ("p", "Status <b>Hadir/Lewat</b> dikira automatik apabila anda Daftar Masuk, berdasarkan sesi <i>anda</i> — guru PTG tidak dinilai dengan 07:30 AM."),
          ("end",)]
    b += common_install("<b>Guru PTG:</b> semak polisi PTG anda pada terminal selepas log masuk; ia dipaparkan dalam format AM/PM mengikut sesi anda.")
    b += common_login()
    b += [("h2", "☀", "Rutin harian guru", "Lima langkah setiap hari persekolahan."),
          ("timeline", [("Tiba di sekolah", "Imbas QR poster di pagar (pilihan) → app terbuka → semak nama/ID dan jam AM/PM."),
                       ("Daftar Masuk", "Klik <b>DAFTAR MASUK</b> semasa tiba (catatan lokasi tiada wajib). Status Hadir/Lewat terpapar automatik."),
                       ("Di luar kerana tugas rasmi", "Jangan Daftar Masuk. Hantar borang <b>Status Khas</b> dengan tarikh, kategori dan rujukan (mesyuarat PPD/JPN/KPM, kursus/bengkel, dan seumpamanya)."),
                       ("Daftar Keluar", "Klik <b>DAFTAR KELUAR</b> semasa pulang — ikut sesi anda (PG/PTG)."),
                       ("Semakan 10 saat", "Buka <b>Takwim</b>: titik hijau/kuning hari ini dan log peribadi menunjukkan Masuk &amp; Keluar lengkap sebelum tutup app.")]),
          ("phones", PHONE_TERMINAL),
          ("end",)]
    b += common_statuses()
    b += [("h2", "✎", "Status khas, takwim &amp; log peribadi", ""),
          ("table", ["Fungsi (nama skrin)", "Cara guru menggunakannya"],
           [["<b>MAKLUMAN CUTI / URUSAN RASMI</b>", "Tarikh + kategori (Urusan Rasmi/Mesyuarat, Kursus/Bengkel, CRK, Cuti Sakit) + butiran rujukan/lokasi. Diperlukan untuk hari di luar sekolah; AKP/Pentadbir akan mengesahkan/UBAH jika perlu."],
            ["<b>TAKWIM KEHADIRAN</b>", "Navigasi bulan; klik tarikh untuk lihat rekod anda hari itu. Tarikh yang sama mengisi borang status khas. Hijau=Hadir, kuning=Lewat, biru=Cuti/Urusan."],
            ["<b>LOG KEHADIRAN PERIBADI</b>", "Hanya rekod anda. Guna untuk semak pola lewat/lupa punch sebelum pentadbir menyusuli."],
            ["<b>BULETIN RASMI SEKOLAH (CMS)</b>", "Pengumuman pentadbir di bahagian atas portal — baca setiap pagi."]]),
          ("end",)]
    b += [("h2", "?", "Situasi guru — tindakan segera", ""),
          ("table", ["Situasi", "Tindakan guru"],
           [["Terlupa Daftar Masuk, teringat kemudian", "Daftar Masuk serta-merta (mungkin Lewat) + maklumkan sebab kepada AKP. Jangan biarkan hari itu kosong."],
            ["Terlupa Daftar Keluar", "Maklumkan AKP hari yang sama/esoknya. Pembetulan masa dibuat pentadbir melalui UBAH dengan catatan — bukan direka semula oleh guru."],
            ["Punch di luar kerana mesyuarat/kursus", "Jangan punch hadir. Hantar Status Khas dengan rujukan; pentadbir sahkan."],
            ["Sistem/GPS gagal atau lewat merekod kerana sistem", "WhatsApp Pengetua serta-merta (lihat bawah) + tangkap layar ralat. Tunggu pengesahan sebelum dikira hadir."],
            ["Tersalah tekan kategori/status", "Maklumkan AKP dengan tarikh/jam/status betul untuk pembetulan beraudit."]]),
          ("end",)]
    b += common_fail_whatsapp()
    b += [("h2", "⚑", "Lapor masalah teknikal ke Dev", ""),
          ("flow", [("1 · Portal Guru bahagian bawah", "Buka <b>LAPOR MASALAH KE DEV</b> di bawah Portal Staff."),
                    ("2 · Pilih kategori", "Masalah Daftar Masuk/Keluar, Log Masuk Gmail, Rekod Tidak Muncul Pada Admin, Audit Rekod atau Cadangan."),
                    ("3 · Nyatakan spesifik", "Masa, tindakan dilakukan, mesej ralat — jangan hanya tulis “tidak boleh”."),
                    ("4 · Hantar + WhatsApp AKP", "Klik <b>HANTAR LAPORAN KE DEV</b> dan hantar tangkap layar kepada AKP untuk tindakan pantas.")]),
          ("end",)]
    b += common_trouble()
    b += [("h2", "✓", "Senarai semak guru", ""),
          ("check", ["Pagi: log masuk Gmail betul, Daftar Masuk selesai, status Hadir/Lewat seperti jangkaan",
                       "Hari urusan luar: Status Khas dihantar dengan rujukan — tiada Daftar Masuk palsu",
                       "Petang: Daftar Keluar selesai; Takwim/log hari ini lengkap",
                       "Setiap minggu: semak Takwim untuk pola lewat/lupa dan betulkan tabiat punch"]),
          ("end",)]
    b += common_notyet()
    return b


# ---------------------------------------------------------------- Staff
def manual_staff():
    b = []
    b += [("h2", "S", "Siapa manual Staff ini?", "Semua warga yang menggunakan <b>Portal Staff</b> — 116 guru dan 14 AKP (130 warga). Manual ini memberi asas pengendalian aplikasi yang sama untuk semua, tanpa mengira jawatan. Jika anda guru, rujuk juga manual Guru untuk butiran sesi PG/PTG/PPKI."),
          ("table", ["Perkara", "Penjelasan ringkas"],
           [["ID anda", "<code>G001–G116</code> (guru) atau <code>A001–A014</code> (AKP). ID bukan kata laluan."],
            ["Log masuk rasmi", "Gmail yang dipetakan pentadbir kepada ID anda (lihat “Log masuk” di bawah)."],
            ["Tema paparan", "GELAP / CERAH / MERAH di header — pilihan tersimpan pada peranti anda."],
            ["Peranti kongsi", "Sentiasa tekan <b>[KELUAR]</b> selepas digunakan pada PC kongsi."]]),
          ("end",)]
    b += common_install()
    b += common_login()
    b += [("h2", "☀", "Penggunaan harian aplikasi", ""),
          ("flow", [("1 · Buka ikon PWA", "Ikon “e-Hadir Jugra” di skrin utama — bukan pautan WhatsApp setiap hari."),
                    ("2 · Baca buletin", "Bahagian atas Portal Staff — pengumuman CMS pentadbir."),
                    ("3 · Daftar Masuk", "Klik semasa tiba; jam AM/PM + tarikh penuh BM terpapar. Status auto ikut sesi anda."),
                    ("4 · Daftar Keluar", "Klik semasa pulang. Butang dilumpuhkan semula apabila sudah lengkap."),
                    ("5 · Semak Takwim/log", "Pastikan hari itu menunjukkan Masuk &amp; Keluar sebelum tutup app.")]),
          ("phones", PHONE_TERMINAL),
          ("end",)]
    b += [("h2", "▤", "Fungsi-fungsi Portal Staff (nama skrin sebenar)", ""),
          ("table", ["Nama skrin", "Untuk apa"],
           [["<b>BULETIN RASMI SEKOLAH (CMS)</b>", "Pengumuman pentadbir — baca, tiada tindakan."],
            ["<b>IDENTITI STAFF / GURU AKTIF</b>", "Paparan ID/nama/sesi anda. Dalam mod rasmi ikut Gmail log masuk; dalam mod ujian pilih sendiri."],
            ["<b>TERMINAL DAFTAR MASUK / KELUAR</b>", "Jam masa nyata 12-jam AM/PM, polisi sesi anda, catatan pilihan, butang Daftar Masuk/Keluar."],
            ["<b>MAKLUMAN CUTI / URUSAN RASMI</b>", "Rekod Urusan Rasmi, Kursus/Bengkel, CRK atau MC dengan tarikh + rujukan."],
            ["<b>TAKWIM KEHADIRAN</b>", "Kalendar bulanan penuh (hari, tarikh, bulan, tahun). Klik tarikh → butiran rekod hari itu."],
            ["<b>LOG KEHADIRAN PERIBADI</b>", "Rekod anda sahaja — semak kelengkapan harian/mingguan."],
            ["<b>LAPOR MASALAH KE DEV</b>", "Borang isu teknikal di bawah portal — dihantar ke konsol Dev."],
            ["<b>TUKAR KE ADMIN / DEV</b>", "Butang navigasi ruang kerja (dalam mod tempatan). Dalam mod rasmi, ruang kerja ikut peranan Gmail anda."]]),
          ("end",)]
    b += common_statuses()
    b += common_fail_whatsapp()
    b += [("h2", "?", "Situasi biasa &amp; apa yang perlu dilakukan", ""),
          ("table", ["Situasi", "Tindakan"],
           [["Terlupa punch masuk/keluar", "Lakukan sebaik teringat jika masih hari sama; maklumkan AKP untuk pengesahan/pembetulan jika masa telah berlalu."],
            ["Salah tekan / tersalah status", "Maklumkan AKP dengan butiran betul — pentadbir betulkan melalui UBAH (jejak audit)."],
            ["Sedang urusan luar / cuti", "Gunakan borang Status Khas; jangan Daftar Masuk dari luar untuk tugas luar."],
            ["Sistem gagal / punch tidak berjaya", "Tangkap layar + WhatsApp Pengetua serta-merta (interim) + lapor melalui borang Dev."],
            ["Tukar telefon / clear data", "Mod rasmi: pasang semula PWA dan log masuk Gmail sama. Mod tempatan: data peranti lama tidak berpindah."],
            ["Token log masuk tamat", "Log masuk Google semula — normal setiap sesi baharu."]]),
          ("end",)]
    b += common_trouble()
    b += [("h2", "✓", "Semakan pantas harian", ""),
          ("check", ["Pagi — Daftar Masuk selesai dan status betul (Hadir/Lewat ikut sesi)",
                       "Hari luar/cuti — Status Khas dihantar dengan rujukan",
                       "Petang — Daftar Keluar selesai; Takwim hari ini bertitik lengkap",
                       "Masalah teknikal — dilaporkan melalui borang Dev + tangkap layar kepada AKP"]),
          ("end",)]
    b += common_notyet()
    return b


# ---------------------------------------------------------------- AKP
def manual_akp():
    b = []
    b += [("h2", "A", "Peranan AKP dalam sistem", "14 AKP (A001–A014) menggunakan Portal Staff untuk kehadiran sendiri. Sebahagian tugas sokongan pentadbiran dijalankan bersama pentadbir — <b>kuasa dalam sistem bergantung pada peranan Gmail anda</b>, bukan jawatan semata-mata."),
          ("table", ["Peranan sistem", "Siapa (lalai daripada data induk)", "Kuasa"],
           [["<code>teacher</code>", "Kebanyakan AKP (A001–A005, A007–A014)", "Punch sendiri, status khas sendiri, lapor masalah. <b>Tidak boleh</b> mengubah rekod warga lain."],
            ["<code>admin</code>", "<b>A006</b> Ketua Pembantu Tadbir (+ G001–G006 pentadbir guru)", "Monitor 130 warga, UBAH status, Direktori Gmail, CMS, eksport CSV, lapor insiden — seperti manual Pentadbir."],
            ["<code>developer</code>", "Akaun Dev yang dilantik sahaja", "Telemetri penuh, backend &amp; diagnostik."]]),
          ("warn", "<b>Sempadan tugas:</b> AKP berperanan <code>teacher</code> membantu menyediakan senarai susulan, menghubungi warga dan menyemak pemetaan Gmail — tetapi <b>klasifikasi status dan perubahan rasmi</b> dilakukan pentadbir berkuasa <code>admin</code>. Jangan berkongsi akaun/log masuk pentadbir untuk membuat kerja ini."),
          ("end",)]
    b += [("h2", "☀", "Kehadiran AKP sendiri", "AKP sesi PG: masuk 07:30 AM, pulang 02:30 PM mengikut CMS semasa."),
          ("timeline", [("Pagi", "Pasang/log masuk PWA seperti semua staf → Daftar Masuk di pejabat/pintu."),
                       ("Sepanjang hari", "Urusan pejabat luar/dalam: catat Status Khas jika diarahkan keluar untuk urusan rasmi."),
                       ("Petang", "Daftar Keluar sebelum pulang; semak Takwim/log sendiri lengkap."),
                       ("Gagal punch", "WhatsApp Pengetua serta-merta (prosedur interim) + maklumkan rakan pentadbir.")]),
          ("end",)]
    b += common_install()
    b += common_login()
    b += [("h2", "⇄", "Sokongan pemantauan harian (bersama pentadbir)", ""),
          ("flow", [("1 · Dapatkan senarai belum rekod", "Daripada pentadbir/Monitor: tapis <b>Belum Direkod</b> pada tarikh hari ini (PG pagi, PTG petang)."),
                    ("2 · Hubungi setiap nama", "Telefon/WhatsApp kelas. Catat masa dihubungi dan maklum balas dalam nota kerja pejabat (bukan dalam sistem jika anda tiada kuasa UBAH)."),
                    ("3 · Serah klasifikasi kepada pentadbir", "Maklum balas diserahkan untuk pentadbir tentukan: sahkan Hadir/Lewat, Urusan/Kursus, MC/CRK/Cuti Bersebab, atau Tidak Bersebab."),
                    ("4 · Sahkan penutupan hari", "Selepas pentadbir mengklasifikasikan, sahkan senarai Belum Hadir/Tidak Hadir telah diselesaikan atau mempunyai sebab tertangguh yang tercatat.")]),
          ("table", ["Maklum balas warga yang anda terima", "Serahkan kepada pentadbir sebagai…"],
           [["“Saya hadir, terminal gagal”", "Cadangan sahkan Hadir/Lewat + sebab teknikal (pentadbir UBAH dengan catatan)."],
            ["“Saya di mesyuarat/kursus luar”", "Status khas Urusan/Kursus + tempat/rujukan untuk disahkan."],
            ["“Saya MC/CRK/kecemasan”", "Klasifikasi MC/CRK/Cuti Bersebab dengan dokumen/rujukan mengikut peraturan sekolah."],
            ["Tidak dapat dihubungi / tiada makluman", "Sebutkan masa &amp; kaedah cubaan — pentadbir memutuskan Tidak Hadir (Tidak Bersebab) hanya mengikut proses sekolah."]]),
          ("end",)]
    b += [("h2", "▤", "Tugas sokongan Direktori, CMS &amp; eksport", ""),
          ("table", ["Tugas", "Langkah selamat"],
           [["<b>Semak pemetaan Gmail</b>", "Bandingkan senarai 130 ID: ID tiada email / email pendua / ejaan salah. Serahkan senarai pembetulan kepada pentadbir — perubahan dibuat dalam <b>02 Direktori Gmail → EDIT → SIMPAN</b> oleh pemegang peranan admin."],
            ["<b>Import pukal</b>", "Sediakan CSV <code>ID,EMAIL,NAMA,ROLE,JAWATAN</code>. Pentadbir semak dahulu, kemudian <b>IMPORT CSV PUKAL</b> atau pilih fail .csv. Selepas import, semak semula kiraan dan beberapa sampel ID."],
            ["<b>Poster QR</b>", "Cetak <b>Poster QR Daftar Kehadiran</b> daripada CMS (pentadbir), tampal di pintu/pejabat, dan maklumkan jika poster/token diganti."],
            ["<b>Eksport &amp; arkib</b>", "Eksport CSV laporan harian atas arahan pentadbir, namakan fail mengikut tarikh, simpan di lokasi rasmi pejabat. Jangan padam rekod sistem asal."],
            ["<b>Lapor insiden</b>", "Isu berulang (sync/Gmail/rekod salah): tab <b>04 Lapor Insiden ke Dev</b> (pemegang admin) atau borang Lapor Masalah pada Portal Staff untuk isu punch sendiri, disertakan tangkap layar."]]),
          ("end",)]
    b += common_fail_whatsapp()
    b += [("h2", "✓", "Senarai semak AKP", ""),
          ("check", ["Kehadiran sendiri: Masuk &amp; Keluar direkod, Takwim lengkap",
                       "Senarai Belum Rekod hari ini telah dihubungi dan maklum balas diserahkan kepada pentadbir",
                       "Sebarang perubahan Gmail/ID disemak pentadbir sebelum disimpan/import",
                       "Poster QR di tempatnya; eksport/arkib arahan pentadbir selesai",
                       "Isu teknikal berulang dilaporkan ke Dev dengan tangkap layar"]),
          ("end",)]
    b += common_notyet()
    return b


# ---------------------------------------------------------------- Pentadbir
def manual_pentadbir():
    b = []
    b += [("h2", "P", "Kuasa &amp; tanggungjawab pentadbir", "Peranan sistem <code>admin</code> — lalai <b>G001 Pengetua, G002–G006 Penolong Kanan, dan A006 Ketua Pembantu Tadbir</b>. Pentadbir memantau kesemua 130 warga setiap hari dan membuat klasifikasi rasmi. <b>Pengetua (G001)</b> ialah ketua pentadbir dan pengesah WhatsApp interim."),
          ("table", ["Tab pentadbir", "Kuasa anda"],
           [["<b>01 Pemantauan Harian</b>", "Lihat KPI 130 warga, tapis, <b>UBAH</b> status dengan catatan audit, eksport CSV, Takwim pelaporan."],
            ["<b>02 Direktori Gmail (130)</b>", "Petakan ID→Gmail→peranan; import pukal; eksport templat Users untuk Sheets."],
            ["<b>03 CMS Portal Sekolah</b>", "Identiti sekolah, masa PG/PTG, buletin, poster QR &amp; token."],
            ["<b>04 Lapor Insiden ke Dev</b>", "Hantar tiket teknikal/audit kepada Dev Console."],
            ["<b>05 Laporan Penuh (Excel/PDF)</b>", "Ringkasan + matriks ikut <b>Minggu (nombor minggu ISO)</b>, <b>Bulan (nama bulan, 1–akhir bulan)</b> atau julat tarikh; skop semua 130 warga atau seorang individu. Muat turun <b>Excel .xlsx</b> (Ringkasan, Rekod Harian, Matriks) atau cetak/simpan PDF A4 landscape yang kemas."]]),
          ("end",)]
    b += common_install()
    b += common_login()
    b += [("h2", "☀", "SOP pemantauan harian (inti manual ini)", ""),
          ("timeline", [("Sebelum sesi bermula", "Semak General Dashboard di Dev (hijau/oren/merah/hitam) dan buletin CMS yang perlu berjalan hari ini."),
                       ("Selepas waktu masuk PG (07:30 AM) &amp; PTG (ikut CMS)", "Tapis <b>Belum Direkod</b>. Hubungi setiap nama — jangan melabel sebelum menyiasat (ramai terlupa punch)."),
                       ("Klasifikasikan melalui UBAH", "Tulis catatan sebab untuk setiap perubahan. Gunakan jadual status di bawah dengan konsisten. Dalam modal UBAH pentadbir juga boleh <b>betulkan Masa Masuk/Keluar</b> (cth. staf tersalah tekan di luar waktu sekolah) atau <b>padam rekod</b> yang salah itu dengan butang Padam Rekod Ini — catatan sebab wajib dan tindakan direkodkan dalam telemetri."),
                       ("Akhir sesi", "Semak semula: Hadir belum punch-out dan masih Belum Direkod. Selesaikan atau tandakan tertangguh dengan sebab."),
                       ("Tutup hari / mingguan", "Sahkan KPI Belum Hadir/Tidak Hadir = 0 selepas susulan (atau berbaki dengan sebab bertulis). Eksport CSV untuk arkib; jana <b>Laporan Penuh (tab 05)</b> ikut Minggu/Bulan atau individu dalam Excel (.xlsx) / PDF; semak Trend 7 Hari untuk pola berulang.")]),
          ("end",)]
    b += common_statuses(detail=True)
    b += [("h2", "✎", "UBAH dengan betul — contoh catatan", ""),
          ("table", ["Situasi", "UBAH kepada", "Contoh catatan audit"],
           [["Terminal gagal, guru disahkan loceng", "Hadir", "<code>[Admin] Disahkan hadir oleh guru loceng 07:31 AM; terminal ralat.</code>"],
            ["Mesyuarat PPD ditemui kemudian", "Urusan Rasmi", "<code>[Admin] Mesyuarat PPD Kuala Langat; surat arahan dirujuk.</code>"],
            ["Kecemasan keluarga yang dibenarkan", "Cuti Bersebab", "<code>[Admin] Kecemasan; dibenarkan Pengetua.</code>"],
            ["Tak dapat dihubungi, tiada makluman selepas proses sekolah", "Tidak Hadir (Tidak Bersebab)", "<code>[Admin] Dihubungi 08:05 &amp; 08:20 AM tiada jawapan; tindakan susulan PK Pentadbiran.</code>"],
            ["Terlupa Daftar Keluar semalam", "Hadir (kekalkan) / betulkan masa keluar", "<code>[Admin] Terlupa punch-out; disahkan bertugas hingga tamat program.</code>"],
            ["Tersalah tekan di luar waktu sekolah", "Betulkan Masa Masuk/Keluar, atau padam rekod", "<code>[Admin] Salah tekan 09:00 PM di rumah — dibetulkan kepada masa sebenar / dipadamkan.</code>"]]),
          ("warn", "<b>Peringatan:</b> <code>Tidak Hadir (Tidak Bersebab)</code> mempunyai implikasi tatatertib — hanya selepas cubaan menghubungi yang munasabah dan mengikut proses sekolah yang sewajarnya. Catatan yang samar (“tiada maklumat”) tidak mencukupi untuk audit."),
          ("end",)]
    b += [("h2", "▤", "Direktori Gmail — tadbir pemetaan ID dengan selamat", ""),
          ("flow", [("1 · Semak ID", "Cari ID/nama; satu Gmail untuk satu ID sahaja, tiada pendua."),
                    ("2 · EDIT &amp; simpan", "Isi Gmail, jawatan/kategori/sesi, peranan (<code>teacher/admin/developer</code>) → <b>SIMPAN KE DIREKTORI</b>."),
                    ("3 · Import pukal berhati-hati", "CSV <code>ID,EMAIL,NAMA,ROLE,JAWATAN</code> → semak pringkatat, import, kemudian kira semula sampel dan jumlah dipetakan."),
                    ("4 · Sandaran", "<b>MUAT TURUN TEMPLAT 130 WARGA</b> sebelum perubahan besar; simpan versi bertarikh di lokasi rasmi.")]),
          ("p", "Pentadbir <b>tidak</b> menetapkan kata laluan Google staf. Staf mengurus password + 2FA sendiri di Google. Jika Gmail bertukar, kemas kini pemetaan dan minta staf uji log masuk semula pada hari yang sama."),
          ("end",)]
    b += [("h2", "❖", "CMS Portal Sekolah, masa &amp; poster QR", ""),
          ("table", ["Tetapan", "Panduan pentadbir"],
           [["Identiti sekolah", "Nama penuh rasmi dan kod <b>BEA1066</b> — dipaparkan di header dan portal guru."],
            ["Masa PG", "Masuk <b>07:30 AM</b>, Pulang <b>02:30 PM</b> (paparan 12-jam; nilai disimpan HH:mm)."],
            ["Masa PTG", "<b>Sahkan waktu rasmi sesi petang sekolah.</b> Nilai kini hanya lalai 12:30 PM–06:30 PM — tetapkan yang betul dalam CMS kerana ia menentukan status Lewat 41 guru PTG."],
            ["Buletin", "Tajuk + isi lengkap (tarikh/masa/tempat/tindakan) → <b>TERBITKAN PENGUMUMAN</b>. Semak ia terpapar di Portal Staff."],
            ["Poster QR", "Cetak <b>Poster QR Daftar Kehadiran</b>, tampal di pagar/pejabat. <b>Jana token baharu</b> jika poster lama hilang/disalahguna; poster lama kemudian tidak sah."]]),
          ("end",)]
    b += common_fail_whatsapp()
    b += [("h2", "⚑", "Lapor Insiden ke Dev &amp; tadbir mingguan", ""),
          ("table", ["Perkara", "Tindakan pentadbir"],
           [["Tiket Dev (tab 04)", "Pilih kategori, nyatakan ID/nama, masa, skrin ralat — Dev akan nampak dalam Telemetry Stream. Susuli isu yang menjejaskan rekod hari itu dengan Dev/AKP."],
            ["Eksport &amp; arkib", "Eksport CSV ikut penapis tarikh/status untuk arkib rasmi. Kekalkan fail mengikut polisi simpanan sekolah."],
            ["Pola berulang", "Guna Trend 7 Hari + senarai auto/lupa punch (akan datang dalam pelan lokasi) untuk kaunseling — bukan hukuman automatik semata-mata."],
            ["Perubahan besar", "Sebarang perubahan Gmail pukal, masa PTG, token QR atau pengumuman besar: buat, semak paparan portal guru/admin, kemudian maklumkan warga melalui saluran rasmi."]]),
          ("end",)]
    b += [("h2", "✓", "Senarai semak penutup hari pentadbir", ""),
          ("check", ["Semua 130 warga: direkod Hadir/Lewat (masuk &amp; keluar) atau diklasifikasikan dengan catatan",
                       "KPI Belum Hadir/Tidak Hadir selesai atau berbaki dengan sebab bertulis dan pemilik susulan",
                       "Buletin hari berikutnya diterbitkan jika perlu; poster QR di tempatnya",
                       "Insiden teknikal hari ini dihantar ke Dev; eksport arkib disimpan"]),
          ("end",)]
    b += common_notyet()
    return b


# ---------------------------------------------------------------- Developer
def manual_developer():
    b = []
    b += [("h2", "D", "Skop manual Developer (paling terperinci)", "Manual ini menerangkan seni bina, model data, runtime hadapan/belakang, Dev Console, deployment production, ujian, penyelesaian masalah dan pelan integrasi masa hadapan. Bahagian yang ditanda <b>belum dilaksanakan</b> ialah perancangan — jangan anggap sudah berfungsi."),
          ("err", "<b>Amaran mod tempatan:</b> tanpa GAS/OAuth, identiti boleh dipilih sesiapa dan data tersimpan berasingan pada setiap peranti. Mod tempatan hanya untuk ujian/demo. Rekod rasmi memerlukan deployment Seksyen 6."),
          ("end",)]
    b += [("h2", "⌘", "Inventori fail dalam folder FINAL", ""),
          ("table", ["Fail", "Peranan"],
           [["<code>index.html</code>", "PWA bersepadu: Portal Staff, Pentadbir/AKP, Dev. CSS tema GELAP/CERAH/MERAH di dalamnya; Code.gs penuh terbenam sebagai blok <code>codegs-plain</code>."],
            ["<code>Code.gs</code>", "Backend Google Apps Script — **sumber kebenaran tunggal** yang sama dengan blok terbenam dalam portal Dev."],
            ["<code>Users_SEED_130.csv</code>", "Seed tab <code>Users</code>: <code>id,email,name,role,position,createdAt,category,session,ppki</code> (email kosong sehingga pentadbir mengisi)."],
            ["<code>theme.css</code>", "Design system diekstrak daripada <code>index.html</code> oleh skrip bina (rujukan; portal kekal satu fail)."],
            ["<code>manifest.webmanifest</code>, <code>sw.js</code>, ikon", "PWA: pemasangan, cache aset, navigasi network-first dengan fallback cache."],
            ["<code>server.py</code> / <code>start.bat</code> / <code>start.sh</code>", "Server ujian tempatan stdlib sahaja — bukan hos production."],
            ["<code>build/build_final.py</code>", "Penjana semula <code>index.html</code> + <code>theme.css</code> + <code>Users_SEED_130.csv</code> daripada HTML asal + Excel + <code>Code.gs</code>. Gagal kuat (assert) jika kiraan Excel berubah."],
            ["<code>build/build_manuals.py</code>", "Penjana 6 manual ini (HTML sumber dalam <code>manuals-src/</code>, PDF dicetak melalui Chrome headless)."],
            ["<code>Manual-Pengguna-*.pdf</code>", "Manual mengikut peranan: Umum, Guru, Staff, AKP, Pentadbir, Developer (fail ini)."],
            ["<code>plan-integrasi-pengimbasan-wajah.md</code>", "Pelan wajah/foto + keputusan platform Cloudflare/Firebase. <b>Perancangan sahaja.</b>"],
            ["<code>plan-integrasi-pengesanan-lokasi.md</code>", "Pelan geofence Daftar Masuk, aturan WhatsApp Pengetua interim dan auto punch-out. <b>Perancangan sahaja.</b>"],
            ["<code>README.md</code>", "SOP harian, deployment, token dan penyelesaian masalah — ringkasan operasi rasmi."]]),
          ("end",)]
    b += [("h2", "⬢", "Seni bina &amp; aliran data", "Satu PWA statik; semua logik peranan di backend. Tiada server aplikasi sendiri."),
          ("flow", [("1 · Telefon (PWA)", "HTML/CSS/JS satu fail. Kalkulator sesi, Takwim, cache SW. Id token dalam sessionStorage sesi GAS."),
                    ("2 · Google OAuth", "Pelayar dapat ID Token Google; backend semak semula dengan TokenInfo API (termasuk <code>aud</code> jika CLIENT_ID ditetapkan)."),
                    ("3 · Apps Script", "<code>doPost</code> kunci skrip → sahkan token → cari Users → RBAC <code>enforceRole</code> → handler → respons JSON."),
                    ("4 · Sheets", "<code>Users / Attendance / CMS_Config / TelemetryLogs</code> — sumber kebenaran mod rasmi."),
                    ("5 · Mod tempatan", "Tanpa GAS: <code>localStorage</code> peranti sahaja (ujian). Tiada sync antara peranti.")]),
          ("table", ["Sambungan", "Butiran"],
           [["Hadapan → GAS", "<code>POST</code> JSON <code>{action, idToken, payload, clientMeta}</code> ke URL Web App <code>/exec</code> dengan <code>text/plain</code> (elak preflight CORS). Respons <code>{success, data|error}</code>."],
            ["Polling Dev", "Apabila di ruang Dev dan GAS+token tersedia, telemetri ditarik setiap ±12 saat; General/Section Dashboard disemak semula setiap 5 saat dan setiap peristiwa baharu."],
            ["Service Worker", "Navigasi network-first (fallback cache <code>index.html</code>); aset same-origin cache-first. Naikkan <code>CACHE_VERSION</code> dalam <code>sw.js</code> untuk perubahan besar."]]),
          ("end",)]
    b += [("h2", "▦", "Model data induk (130 warga)", "Dijana semula daripada <i>Senarai Nama Guru dan AKP Berakhir 3 Nov 2026.xlsx</i> oleh <code>build_final.py</code> — jangan sunting ID/pasangan sesi secara manual dalam HTML."),
          ("table", ["Medan staf", "Sumber / peraturan"],
           [["<code>id</code>", "Guru <code>G001–G116</code> mengikut BIL Excel; AKP <code>A001–A014</code>."],
            ["<code>name</code>", "Nama penuh Excel (aksara tak ketara dibersihkan)."],
            ["<code>position</code>", "Jawatan + gred: <code>&lt;Jawatan&gt; (&lt;Gred&gt;)</code>."],
            ["<code>category/session/ppki</code>", "Guru: PG <b>75</b>, PTG <b>41</b> (saling eksklusif daripada lajur PG/PTG Excel); PPKI flag <b>12</b> (kesemuanya PG). AKP: <code>PG</code> (Excel tidak menanda sesi AKP)."],
            ["<code>role</code>", "Dijana: <code>admin</code> bagi G001–G006 (Pengetua + lima PK) dan A006 (Ketua Pembantu Tadbir); selebihnya <code>teacher</code>. Dev mesti ditukar manual kepada <code>developer</code> di Direktori/Users."],
            ["<code>email</code>", "Kosong dalam seed. Pentadbir mengisi Gmail berdaftar; itulah kunci log masuk mod GAS."]]),
          ("warn", "<b>Migrasi seed:</b> apabila portal dibuka, data induk baharu menang untuk nama/jawatan/kategori/sesi/PPKI, manakala <code>email</code> dan <code>role</code> tempatan yang disimpan dikekalkan mengikut ID; rekod tambahan luar 130 induk juga dikekalkan. Ini memperbaiki sesi lama yang salah tanpa memadam pemetaan Gmail tempatan."),
          ("end",)]
    b += [("h2", "▣", "Runtime hadapan — kunci storan &amp; fungsi utama", ""),
          ("table", ["Perkara", "Butiran teknikal"],
           [["Kunci <code>localStorage</code>", "<code>ehadir_jugra_theme</code> · <code>ehadir_jugra_client_id</code> · <code>ehadir_jugra_gas_url</code> · <code>ehadir_jugra_users_v1</code> · <code>ehadir_jugra_att_v1</code> · <code>ehadir_jugra_cms_v1</code> · <code>ehadir_jugra_tel_v1</code>. Token hanya dalam <code>sessionStorage</code>."],
            ["Masa &amp; takwim", "<code>formatTime12()</code>/<code>formatClock12()</code> — paparan 12-jam AM/PM; <code>formatDateLong()</code> — hari, tarikh, bulan, tahun BM; <code>renderTakwim()</code> — grid Isnin–Ahad 42 sel, titik status, klik tetapkan tarikh (Staff: borang status khas; Admin: tarikh monitor). Polisi lewat ikut <code>sessionPolicy()</code> (PG vs PTG)."],
            ["Sync GAS", "<code>syncToGas()</code> dipanggil oleh check-in/out, status khas, override, simpan user/bulk, config CMS, terbit buletin. Rekod tempatan ditanda <code>synced:true/false</code>; kegagalan direkod telemetri kategori <code>SYNC</code>. Setiap telemetri (selain SYNC) turut dihantar melalui <code>RECORD_TELEMETRY</code> secara guard-rekursi."],
            ["QR poster", "URL <code>?id=Gxxx&amp;t=&lt;token&gt;</code>; <code>initQrParams()</code> pra-pilih ID dan sahkan token terhadap CMS (mod tempatan). Pustaka QR lazy-load CDN; tanpa sambungan URL penuh kekal dipaparkan."],
            ["Status enum semasa", "<code>Hadir, Lewat, Urusan Rasmi, Kursus / Bengkel, CRK, Cuti Sakit (MC), Cuti Bersebab, Tidak Hadir (Tidak Bersebab), Belum Direkod</code> (status terakhir ialah terbitan paparan bagi tiada rekod)."],
            ["Laporan Penuh (tab 05)", "<code>computeReportData()</code> mengira ikut minggu ISO / bulan / julat × skop penuh/individu; <code>buildReportWorkbook()</code> menjana <b>.xlsx</b> sebenar tanpa pustaka luar (ZIP stored + inlineStr, 3 sheet: Ringkasan, Rekod Harian, Matriks) dan <code>printReport()</code> mencetak pratonton yang sama sebagai PDF A4 landscape. Belum Direkod dikira atas hari bekerja Isnin–Jumaat."],
            ["Reset tempatan", "Padam hanya rekod kehadiran + telemetri tempatan; data induk 130 tidak dipadam."]]),
          ("end",)]
    b += [("h2", "⚙", "Backend Code.gs — skema &amp; tindakan API", ""),
          ("table", ["Tab Sheets", "Lajur"],
           [["<code>Users</code>", "<code>id, email, name, role, position, createdAt, category, session, ppki</code>"],
            ["<code>Attendance</code>", "<code>recordId, email, date, checkIn, checkOut, status, remark, updatedAt</code> (masa disimpan HH:mm 24-jam; paparan antara muka 12-jam AM/PM)"],
            ["<code>CMS_Config</code>", "<code>key, value</code>: <code>schoolName, schoolCode, officialTimeIn/Out, officialTimeInPTG/OutPTG, announcementTitle/Body/Date, qrToken</code>"],
            ["<code>TelemetryLogs</code>", "<code>logId, timestamp, actorEmail, actorRole, category, eventName, outcome, details</code>"]]),
          ("table", ["Action (payload ringkas)", "Peranan dibenarkan", "Fungsi"],
           [["<code>VERIFY_GOOGLE_LOGIN</code>", "Gmail berdaftar", "Sahkan token, pulang user + peranan. Gmail luar → telemetri DENIED + ralat."],
            ["<code>FETCH_WORKSPACE_DATA</code>", "Semua berdaftar", "Guru: attendance sendiri sahaja + CMS. Admin/Dev: semua users + attendance + CMS."],
            ["<code>TEACHER_CHECK_IN / OUT / SUBMIT_LEAVE</code>", "<code>teacher</code> (ikut token, bukan email payload)", "Check-in status ikut sesi pengguna dalam Users; cegah rekod berganda hari yang sama; leave ialah upsert mengikut email+tarikh."],
            ["<code>ADMIN_SAVE_USER / BULK_SAVE_USERS / DELETE_USER</code>", "<code>admin, developer</code>", "Upsert menurut ID dahulu kemudian email; bulk untuk import pukal; delete ikut ID/email."],
            ["<code>ADMIN_SET_ATTENDANCE</code>", "<code>admin, developer</code>", "Override pentadbir mengikut staffId/email + tarikh (upsert status, catatan, <b>masa Masuk dan Keluar boleh dibetulkan/dikosongkan</b>). Sasaran tanpa Gmail berdaftar ditolak."],
            ["<code>ADMIN_DELETE_ATTENDANCE</code>", "<code>admin, developer</code>", "Padam satu rekod tersalah key-in ikut email+tarikh dengan sebab wajib; direkodkan sebagai telemetri <code>DELETE_ATTENDANCE</code>."],
            ["<code>ADMIN_SAVE_CMS_CONFIG / PUBLISH_ANNOUNCEMENT</code>", "<code>admin</code>", "Kemaskini identiti/masa/qrToken; terbit buletin + tarikh BM."],
            ["<code>RECORD_TELEMETRY</code>", "Semua berdaftar", "Rekod peristiwa klien ke TelemetryLogs."],
            ["<code>FETCH_TELEMETRY</code>", "<code>developer</code> sahaja", "250 log terkini terbalik."],
            ["<code>doGet</code> (GET)", "Terbuka (health-check sahaja)", "Pulang status OK sistem — berguna untuk uji URL deployment."]]),
          ("table", ["Aspek keselamatan", "Pelaksanaan semasa"],
           [["Pengesahan token", "<code>verifyGoogleToken()</code> memanggil TokenInfo Google, semak <code>email_verified</code>; jika Script Property <code>CLIENT_ID</code> ditetapkan, semak <code>aud</code>. Identiti klien tidak dipercayai."],
            ["RBAC", "<code>enforceRole()</code> pada setiap action admin/Dev. Guru hanya menerima rekod sendiri daripada <code>FETCH_WORKSPACE_DATA</code>."],
            ["Intrusion", "Gmail sah Google tetapi tiada dalam Users → direkod <code>SECURITY_ALERT/UNAUTHORIZED_GMAIL_ACCESS_ATTEMPT/DENIED</code> sebelum ditolak."],
            ["Kunci skrip", "<code>LockService.tryLock(10000)</code>; lock hanya dilepaskan jika berjaya. Potensi baris masa puncak: semua POST bersiri — pantau jika ramai serentak."],
            ["Zona masa", "Semua tarikh/masa backend menggunakan <code>Session.getScriptTimeZone()</code> — tetapkan zon masa skrip kepada Asia/Kuala_Lumpur."]]),
          ("end",)]
    b += [("h2", "◉", "Dev Console — peraturan indikator (sumber kebenaran paparan)", "General Dashboard, Section AKP/Pentadbir dan Section Staff/Guru dijana oleh <code>renderSystemDashboard()</code> dan <code>renderDevRoleDashboards()</code>; disegarkan semasa masuk Dev, setiap telemetri baharu dan selang 5 saat."),
          ("table", ["Indikator General", "HIJAU (ok)", "OREN (warn)", "MERAH (err)", "HITAM (idle)"],
           [["Frontend", "130 warga", "&gt;0 tetapi ≠130", "0 warga", "—"],
            ["Jam 12-jam", "Teks berakhir AM/PM", "—", "Format tidak sepadan", "—"],
            ["GAS/Sheets", "URL + token login", "URL sahaja", "—", "Tiada konfigurasi (mod tempatan)"],
            ["OAuth", "Client ID + URL GAS", "Salah satu sahaja", "—", "Kedua-dua tiada"],
            ["Storan", "Tulis ujian berjaya", "—", "Tulis ujian gagal", "—"],
            ["PWA/SW", "BERDAFTAR", "N/A file:// atau tidak disokong", "GAGAL daftar", "BELUM DIPERIKSA"],
            ["CMS", "Nama+kod lengkap", "—", "Identiti tidak lengkap", "—"],
            ["Sync rekod", "Ada rekod &amp; synced", "Ada pending <code>synced=false</code>", "—", "Belum ada rekod"],
            ["Telemetri", "Ada log, tiada ERROR/DENIED", "Ada ERROR atau DENIED", "—", "0 log"],
            ["Takwim", "42 sel Staff dirender", "Sel ≠42", "—", "—"]]),
          ("table", ["Section dashboard", "Kad &amp; metrik yang dijana"],
           [["<b>AKP/Pentadbir</b>", "Pemantauan Harian (rekod hari ini Hadir/Lewat/Khas/Belum) · Direktori Gmail (<code>x/130</code>) · CMS Sekolah (kod + masa PG/PTG AM/PM) · Buletin · Eksport/Import (eksport terakhir daripada telemetri) · Insiden (kira <code>ADMIN_INCIDENT</code>) — setiap kad dengan butang Buka Fungsi."],
            ["<b>Staff/Guru</b>", "Terminal (jam AM/PM + polisi sesi aktif) · Masuk/Keluar hari ini · Status khas · Log Peribadi Aktif (ID/nama/sesi) · Buletin Portal · Takwim &amp; QR (tarikh dipilih + token) — setiap kad dengan butang Buka Fungsi."]]),
          ("p", "<b>Telemetry Stream:</b> tapis ALL/SUCCESS/DENIED/ERROR, carian, simulasi intrusi, tarik GAS (log Sheets dipetakan semula kepada bentuk tempatan <code>actor/eventName/outcome</code>), klik baris untuk JSON Inspector. <b>Backend tab:</b> teks diambil daripada elemen <code>codegs-plain</code> — mesti sentiasa sama dengan fail <code>Code.gs</code>. <b>Diagnostik:</b> protokol, status SW sebenar, bytes warga, kiraan PG/PTG/PPKI/AKP, pending sync, saiz setiap kunci storage dan polisi semasa."),
          ("end",)]
    b += [("h2", "⇪", "Deployment production — runbook penuh", ""),
          ("flow", [("1 · Cipta Sheet (akaun rasmi sekolah)", "Spreadsheet dimiliki <b>akaun rasmi sekolah</b> yang ditetapkan Pengetua (keutamaan Workspace sekolah; Dev hanya Editor) — bukan akaun peribadi Dev/Pengetua. Import <code>Users_SEED_130.csv</code> sebagai tab <code>Users</code>."),
                    ("2 · Tampal backend", "Extensions → Apps Script: padam editor, tampal keseluruhan <code>Code.gs</code> FINAL, simpan."),
                    ("3 · Initialize", "Jalankan <code>initializeDatabase</code> sekali dan benarkan scope — tab Attendance/CMS/Telemetry dicipta; Users sedia ada tidak ditimpa. Tetapkan zon masa skrip Asia/Kuala_Lumpur."),
                    ("4 · Deploy Web App", "<i>Execute as: Me</i> · <i>Who has access: Anyone</i> (token disahkan dalam kod). Salin URL <code>/exec</code>; uji GET health-check."),
                    ("5 · OAuth Cloud", "Cipta OAuth Client ID jenis Web application; Authorized JavaScript origins = origin HTTPS hos + <code>http://127.0.0.1:8000</code> untuk ujian. Pilihan: Script Property <code>CLIENT_ID</code>."),
                    ("6 · Konfigurasi &amp; hos", "Portal → <code>[⚙ KONFIG GAS/OAUTH]</code> isi Client ID + <b>URL Staff/Guru</b> (semua peranti); pada peranti pentadbir/Dev sahaja tambah <b>URL Pentadbir/AKP</b> (deployment kedua projek sama, atau kosong untuk guna URL sama). Hoskan folder FINAL pada HTTPS.")]),
          ("table", ["Peringkat", "Pengesahan sebelum diedarkan"],
           [["Ujian akaun", "Log masuk Pengetua (admin), guru PG (teacher), guru PTG (teacher), AKP, Dev (developer) — pastikan ruang kerja dan ID aktif betul."],
            ["Pemetaan Gmail", "Semua 130 email diisi, tiada pendua, tiada ejaan salah; eksport templat Users sebagai sandaran."],
            ["Masa PTG", "Sahkan waktu rasmi sesi petang dan tetapkan dalam CMS — jangan biarkan lalai tanpa semakan."],
            ["PWA", "Pasang pada Android Chrome dan iPhone Safari sebenar daripada URL HTTPS; sahkan SW BERDAFTAR dalam Diagnostik."],
            ["QR poster", "Cetak poster baharu, imbas pada telefon, pastikan ID pra-pilih dan token sah."]]),
          ("end",)]
    b += [("h2", "✓", "Ujian &amp; penyelenggaraan", ""),
          ("table", ["Ujian", "Perintah / lokasi"],
           [["Server tempatan", "Windows: double-click <code>start.bat</code>. Linux/macOS: <code>./start.sh</code> atau <code>python3 server.py</code>. Port sibuk → port bebas seterusnya (8000–8099) dipilih automatik; semak URL sebenar pada terminal."],
            ["Sintaks JS", "<code>build_final.py</code> sendiri menjalankan <code>node --check</code> ke atas JS teras dan <code>Code.gs</code> (sebagai .js) dan gagal jika salah."],
            ["Data induk", "<code>build_final.py</code> mengesahkan Excel: 116 guru, 14 AKP, PG 75, PTG 41, PPKI 12 — gagal jika berubah. Kemas kini Excel → jalankan semula bina → semak semula nombor."],
            ["Ujian DOM", "Aliran check-in/out, penapis, override, import CSV berpetik, CMS, QR/token, Takwim, dashboard Dev dan laporan staf telah diuji dalam jsdom semasa pembangunan (73 semakan)."],
            ["Selepas deploy", "Semak General Dashboard: GAS/OAuth hijau selepas log masuk; rekod ujian masuk Sheets; telemetri LOGIN/CHECK_IN direkod."]]),
          ("end",)]
    b += [("h2", "✕", "Penyelesaian masalah mengikut indikator", ""),
          ("table", ["Gejala", "Semak di Dev Console", "Tindakan"],
           [["GAS hitam (IDLE)", "Indikator Backend GAS/OAuth; konfigurasi modal", "Isi URL GAS + Client ID (jika belum). Ini bukan ralat — mod tempatan memang disengajakan."],
            ["GAS/OAuth oren", "Adakah token masih ada (sessionStorage)?", "Log masuk semula Gmail. Token tamat ≈1 jam sesi."],
            ["Sync rekod oren", "Pending sync dalam Diagnostik; telemetri kategori SYNC", "Semak URL GAS/kebenaran deployment/token; rekod kekal tempatan sehingga sync berjaya — jangan padam storage."],
            ["DENIED berulang", "Telemetry Stream: actorEmail + peristiwa", "Gmail luar cuba log masuk atau email staf belum dipetakan. Betulkan Direktori/Users, bukan kod."],
            ["SW oren/merah", "Diagnostik → Service Worker", "Hoskan melalui HTTPS/localhost (bukan file://); semak <code>sw.js</code> boleh dicapai 200."],
            ["Sesi guru salah (PG/PTG)", "Section Staff: Log Aktif + polisi; data induk", "Jangan sunting HTML manual — bina semula daripada Excel betul melalui <code>build_final.py</code>."],
            ["Peranan salah selepas log masuk", "Direktori: medan role; tab Users", "Betulkan <code>role</code> (teacher/admin/developer) dan segarkan semula (log masuk semula)."],
            ["CSV import dilangkau", "Bilangan dilangkau dalam toast/telemetri BULK", "ID mesti wujud (G001–A014) dan email mengandungi @; semak format lajur dan petikan CSV."]]),
          ("end",)]
    b += [("h2", "♿", "Keselamatan, privasi &amp; had semasa", ""),
          ("table", ["Aspek", "Kedudukan semasa"],
           [["Kata laluan", "Tidak disimpan dalam app/Sheets. Pengesahan Google + 2FA pemilik akaun ialah kawalan utama. Jangan minta password staf melalui WhatsApp."],
            ["Token", "ID Token dalam sessionStorage (hilang apabila tab ditutup). QR token bukan bukti identiti."],
            ["Mod tempatan", "Tiada pengesahan identiti — sesiapa boleh memilih ID dan membuka Admin/Dev. Gunakan hanya untuk ujian tempatan. <b>Gerbang peranan hadapan hanya berkuat kuasa selepas log masuk GAS disahkan</b> (<code>teacher</code>→Staff sahaja; <code>admin</code>→Staff+Admin; <code>developer</code>→semua) dan cubaan membuka ruang kerja ditolak direkodkan. <b>Production lock:</b> jika URL GAS telah dikonfigurasi pada peranti, semua pautan hash ruang kerja tanpa log masuk disekat ke skrin pengesahan dan kotak Akses Terus disembunyikan. Penguatkuasaan data sebenar ialah RBAC backend."],
            ["Skala Sheets", "Cukup untuk ±260 rekod/hari; pantau lock serentak waktu puncak, saiz Attendance dan kuota Apps Script."],
            ["Push notification", "Tiada. Pemantauan bersifat tarik (pentadbir membuka dashboard)."],
            ["iOS PWA", "Add to Home Screen melalui Safari; tiada install prompt automatik dan had API pelayar Safari berbanding Android Chrome."]]),
          ("end",)]
    b += [("h2", "◈", "Pelan masa hadapan &amp; keputusan platform (belum dilaksanakan)", ""),
          ("table", ["Integrasi", "Status &amp; keputusan"],
           [["<b>Pengimbasan wajah/selfie</b>", "<b>Belum dibina.</b> Laluan berperingkat: bukti foto semasa → pilot padanan 1:1 (enrollment + kelulusan pentadbir) → keputusan penuh. Rujukan: <code>plan-integrasi-pengimbasan-wajah.md</code>."],
            ["<b>Pengesanan lokasi</b>", "<b>Belum dibina.</b> Keputusan: geofence Daftar Masuk sahaja, mod hibrid nasihat+semakan (#1) / ketat bersyarat (#3), titik+jejari dalam CMS. Rujukan: <code>plan-integrasi-pengesanan-lokasi.md</code>."],
            ["<b>GPS gagal (sementara wajah belum siap)</b>", "<b>Aturan interim SOP:</b> wajib WhatsApp/hubungi <b>Pengetua</b> serta-merta untuk pengesahan; pentadbir merekod melalui UBAH dengan catatan <code>[Disahkan Pengetua via WhatsApp …]</code> dan status <code>DISAHKAN_PENGETUA</code>. Selfie menjadi pengganti hanya selepas modul wajah siap &amp; diuji."],
            ["<b>Auto punch-out</b>", "<b>Belum dibina (pelan).</b> Peraturan: tanda pulang pada tamat sesi + 60 minit, ditanda auto untuk semakan AKP. Mod rasmi memerlukan time-driven trigger GAS; mod tempatan mendamaikan semasa app dibuka."],
            ["<b>Cloudflare/Firebase</b>", "<b>Tidak diperlukan sekarang.</b> Kekalkan GAS+Sheets; hoskan PWA HTTPS mana-mana. Wrangler hanya jika backend berpindah ke Workers; Firebase hanya jika berpindah kepada Auth/Firestore/Storage/Functions. Jangan gabungkan kedua-duanya serentak."]]),
          ("end",)]
    b += [("h2", "✓", "Senarai semak operasi Dev", ""),
          ("check", ["General Dashboard disemak: tiada indikator MERAH yang belum dijelaskan",
                       "GAS/OAuth hijau selepas log masuk akaun ujian setiap peranan",
                       "Sandaran Users (templat CSV) dan eksport laporan semasa disimpan mengikut polisi sekolah",
                       "Perubahan masa PTG, token QR dan peranan developer disemak Pengetua sebelum berkuat kuasa",
                       "Sebarang perubahan Excel disusuli bina semula + semakan kiraan 75/41/12 dan ujian log masuk",
                       "Isu berulang dicatatkan dalam telemetri/insiden — bukan diselesaikan dengan memadam rekod tanpa jejak"]),
          ("end",)]
    return b


MANUALS = [
    ("Umum-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "umum",
     "Manual Umum Pengguna e-Hadir SMK Jugra",
     "Panduan ringkas untuk semua warga: peta sistem, pemasangan PWA, log masuk Gmail, jam AM/PM, Takwim, status dan laluan bantuan — sebelum menggunakan manual khusus peranan anda.",
     ["130 WARGA", "3 RUANG KERJA", "PWA · AM/PM · TAKWIM"], manual_umum),
    ("Guru-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "guru",
     "Manual Guru e-Hadir SMK Jugra",
     "Panduan guru G001–G116: sesi PG/PTG/PPKI, rutin Daftar Masuk/Keluar, status khas, Takwim, log peribadi dan lapor masalah ke Dev.",
     ["GURU G001–G116", "PG · PTG · PPKI", "HARIAN PENUH"], manual_guru),
    ("Staff-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "staff",
     "Manual Staff e-Hadir SMK Jugra",
     "Panduan penggunaan aplikasi harian untuk semua pengguna Portal Staff: asas PWA, log masuk, terminal, status khas, Takwim, log peribadi dan penyelesaian masalah.",
     ["SEMUA WARGA", "PORTAL STAFF", "ASAS PENGGUNAAN"], manual_staff),
    ("AKP-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "akp",
     "Manual AKP e-Hadir SMK Jugra",
     "Panduan anggota sokongan A001–A014: kehadiran sendiri, sokongan susulan pemantauan, semakan pemetaan Gmail, poster QR, eksport arkib dan lapor insiden di bawah pentadbir.",
     ["AKP A001–A014", "SOKONGAN PENTADBIR", "HAD KUASA JELAS"], manual_akp),
    ("Pentadbir-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "pentadbir",
     "Manual Pentadbir e-Hadir SMK Jugra",
     "Panduan Pengetua & Penolong Kanan: SOP pemantauan harian 130 warga, klasifikasi status, Direktori Gmail, CMS & poster QR, pengesahan WhatsApp Pengetua dan tadbir mingguan.",
     ["PENGETUA & PK", "ADMIN G001–G006 · A006", "SOP HARIAN PENUH"], manual_pentadbir),
    ("Developer-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf", "developer",
     "Manual Developer e-Hadir SMK Jugra",
     "Rujukan teknikal paling terperinci: seni bina, model data, backend Code.gs & RBAC, Dev Console, deployment production, ujian, penyelesaian masalah, keselamatan dan pelan integrasi masa hadapan.",
     ["DEVELOPER · PALING TERPERINCI", "GAS · SHEETS · PWA", "RUNBOOK PENUH"], manual_developer),
]


def main():
    chrome = None
    for cand in ("google-chrome", "chromium", "chromium-browser"):
        r = subprocess.run(["which", cand], capture_output=True, text=True)
        if r.returncode == 0:
            chrome = cand
            break
    if not chrome:
        print("BUILD MANUAL GAGAL: google-chrome/chromium tidak ditemui", file=sys.stderr)
        sys.exit(1)
    for pdf_name, slug, title, subtitle, pills, fn in MANUALS:
        html_path = SRC / f"Manual-{slug}.html"
        blocks = fn()
        # pastikan setiap bahagian ditutup dengan ("end",) yang sepadan — render menjana </section> bagi setiap "end"
        content = page(title, cover(title, subtitle, pills), blocks)
        html_path.write_text(content, encoding="utf-8")
        pdf_path = FINAL / pdf_name
        r = subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                            "--virtual-time-budget=3000",
                            f"--print-to-pdf={pdf_path}", "--no-pdf-header-footer",
                            str(html_path)], capture_output=True, text=True)
        if not pdf_path.exists() or pdf_path.stat().st_size < 10000:
            print(f"GAGAL jana {pdf_name}:\n{r.stderr[-2000:]}", file=sys.stderr)
            sys.exit(1)
        print(f"SIAP {pdf_name} ({pdf_path.stat().st_size/1024:.0f} KB)  sumber: manuals-src/Manual-{slug}.html")


if __name__ == "__main__":
    main()
