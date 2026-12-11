#!/usr/bin/env python3
"""
Bina e-Hadir SMK Jugra FINAL daripada fail asal dalam folder induk:
- e-hadir-smk-jugra-unified.html (template + reka bentuk asal)
- Senarai Nama Guru dan AKP Berakhir 3 Nov 2026.xlsx (sumber data berwibawa)
- Code.gs (backend diperbetul, di folder FINAL)

Output:
- ../index.html      (fail bersepadu siap guna)
- ../theme.css       (design system diekstrak daripada index.html)
- ../Users_SEED_130.csv

Skrip ini gagal dengan kuat (assert) jika mana-mana anchor tampalan tidak
ditemui atau semakan sintaks JS/Code.gs gagal — tiada output separuh jalan
yang didiamkan.
"""
import csv
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BUILD_DIR = Path(__file__).resolve().parent
FINAL_DIR = BUILD_DIR.parent
PROJECT_DIR = FINAL_DIR.parent
SRC_HTML = PROJECT_DIR / "e-hadir-smk-jugra-unified.html"
SRC_XLSX = PROJECT_DIR / "Senarai Nama Guru dan AKP Berakhir 3 Nov 2026.xlsx"
CODEGS = FINAL_DIR / "Code.gs"
OUT_HTML = FINAL_DIR / "index.html"
OUT_CSS = FINAL_DIR / "theme.css"
OUT_SEED = FINAL_DIR / "Users_SEED_130.csv"


def fail(msg):
    print(f"BUILD GAGAL: {msg}", file=sys.stderr)
    sys.exit(1)


def rep(html, old, new, label, count=1):
    found = html.count(old)
    if found != count:
        fail(f"[{label}] anchor dijumpai {found} kali, dijangka {count}:\n  {old[:160]!r}")
    return html.replace(old, new)


def build_staff_from_excel():
    try:
        import openpyxl
    except ImportError:
        fail("openpyxl tiada. Pasang: pip install --break-system-packages openpyxl")
    wb = openpyxl.load_workbook(SRC_XLSX, data_only=True)
    ws = wb["GURU_06_08_26"]
    guru, akp, mode, headers = [], [], None, 0
    for r in ws.iter_rows(values_only=True):
        if r[0] == "BIL" and r[1] == "NAMA":
            headers += 1
            mode = "guru" if headers == 1 else "akp"
            continue
        if mode is None or r[0] is None or isinstance(r[0], str) or r[1] is None:
            continue
        rec = {
            "bil": r[0],
            "name": str(r[1]).replace("\xa0", "").strip(),
            "pos": r[2],
            "gred": r[3],
            "PG": bool(r[5]),
            "PTG": bool(r[6]),
            "PPKI": bool(r[7]),
        }
        (guru if mode == "guru" else akp).append(rec)
    if len(guru) != 116 or len(akp) != 14:
        fail(f"Excel: guru={len(guru)} akp={len(akp)}, dijangka 116/14")
    pg = sum(g["PG"] for g in guru)
    ptg = sum(g["PTG"] for g in guru)
    ppki = sum(g["PPKI"] for g in guru)
    if (pg, ptg, ppki) != (75, 41, 12):
        fail(f"Excel: PG={pg} PTG={ptg} PPKI={ppki}, dijangka 75/41/12")
    # Peranan admin diinferensikan daripada jawatan (Pengetua + 5 PK + Ketua Pembantu Tadbir).
    staff = []
    for i, e in enumerate(guru, 1):
        staff.append({
            "id": f"G{i:03d}", "name": e["name"],
            "position": f"{e['pos']} ({e['gred']})",
            "category": "GURU",
            "session": "PG" if e["PG"] else "PTG",
            "ppki": e["PPKI"],
            "role": "admin" if i <= 6 else "teacher",
            "email": "",
        })
    for i, e in enumerate(akp, 1):
        staff.append({
            "id": f"A{i:03d}", "name": e["name"],
            "position": f"{e['pos']} ({e['gred']})",
            "category": "AKP", "session": "PG", "ppki": False,
            "role": "admin" if i == 6 else "teacher",
            "email": "",
        })
    return staff


def main():
    for p in (SRC_HTML, SRC_XLSX, CODEGS):
        if not p.exists():
            fail(f"Fail sumber tiada: {p}")
    staff = build_staff_from_excel()
    codegs = CODEGS.read_text(encoding="utf-8")
    if "</script" in codegs.lower():
        fail("Code.gs mengandungi </script — tidak selamat dibenamkan dalam HTML")
    html = SRC_HTML.read_text(encoding="utf-8")

    # ---------- 1. Betulkan literal newline dalam JS asal (punca app mati) ----------
    n_join = html.count("join('" + "\n" + "')")
    html = html.replace("join('" + "\n" + "')", "join('\\n')")
    n_split = html.count("split(/" + "\n" + "?" + "\n" + "/)")
    html = html.replace("split(/" + "\n" + "?" + "\n" + "/)", "split(/\\r?\\n/)")
    print(f"literal-newline dibaiki: join={n_join}, split={n_split}")
    if n_join < 2 or n_split < 1:
        fail("Corak literal newline asal tidak ditemui seperti dijangka")

    # ---------- 2. Ganti data staff dengan data Excel yang betul ----------
    m = re.search(r"const OFFICIAL_SMK_JUGRA_STAFF = \[.*?\];", html, re.S)
    if not m:
        fail("OFFICIAL_SMK_JUGRA_STAFF tidak ditemui")
    html = html[:m.start()] + "const OFFICIAL_SMK_JUGRA_STAFF = " + json.dumps(staff, ensure_ascii=False) + ";" + html[m.end():]

    # ---------- 3. Head: manifest + id pada style ----------
    html = rep(html, '<meta name="theme-color" content="#000000" />',
               '<meta name="theme-color" content="#000000" />\n'
               '  <meta name="description" content="e-Hadir SMK Jugra (BEA1066) — Sistem Kehadiran Digital 130 warga: Staff, Pentadbir dan Dev dalam satu fail." />\n'
               '  <link rel="manifest" href="manifest.webmanifest" />',
               "head-manifest")
    html = rep(html, "  <style>\n", '  <style id="theme-css">\n', "style-id")

    # ---------- 4. CSS tambahan: bar pecahan, poster QR, cetakan ----------
    extra_css = """
    /* Logo rasmi sekolah (pengganti tanda .mk) */
    .mk-logo { display: grid; place-items: center; background: #ffffff; border: 1px solid var(--line); padding: 3px; flex-shrink: 0; }
    .mk-logo img { display: block; width: 44px; height: auto; }
    /* Bar pecahan status (Admin) */
    .bar-row { display: grid; grid-template-columns: 118px 1fr 52px; gap: 8px; align-items: center; font-family: var(--f); font-size: 11px; margin: 5px 0; }
    .bar-track { height: 10px; border: 1px solid var(--line); background: var(--bg); }
    .bar-fill { height: 100%; background: var(--ok); }
    .bar-fill.warn { background: var(--warn); }
    .bar-fill.info { background: var(--info); }
    .bar-fill.err { background: var(--acc); }
    /* Poster QR boleh cetak (daripada SKGD asal) */
    #printable-qr-poster { text-align: center; }
    #qr-canvas-box { display: flex; justify-content: center; align-items: center; min-height: 190px; padding: 12px; border: 1px dashed var(--line); background: #ffffff; margin: 10px 0; }
    #qr-canvas-box img, #qr-canvas-box canvas { margin: 0 auto; }
    @media print {
      body * { visibility: hidden; }
      #printable-qr-poster, #printable-qr-poster * { visibility: visible; }
      #printable-qr-poster { position: absolute; left: 0; top: 0; width: 100%; border: 2px solid #000 !important; background: #fff !important; color: #000 !important; }
    }
    /* Takwim (kalendar bulanan) */
    .cal-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; margin: 10px 0; }
    .cal-head { font-family: var(--f); font-size: 10px; text-align: center; color: var(--mut); padding: 4px 0; text-transform: uppercase; }
    .cal-cell { min-height: 52px; padding: 6px 4px; text-align: left; display: flex; flex-direction: column; justify-content: space-between; gap: 4px; background: var(--bg); }
    .cal-cell .cal-num { font-family: var(--f); font-size: 13px; font-weight: 700; }
    .cal-cell.out { opacity: 0.38; }
    .cal-cell.today { border-color: var(--fg); box-shadow: inset 0 0 0 1px var(--fg); }
    .cal-cell.sel { background: var(--fg); color: var(--bg); border-color: var(--fg); }
    .cal-cell.sel .cal-dot { border-color: var(--bg); }
    .cal-dot { width: 8px; height: 8px; display: inline-block; background: var(--ok); border: 1px solid var(--line); }
    .cal-dot.warn { background: var(--warn); }
    .cal-dot.info { background: var(--info); }
    .cal-dot.err { background: var(--acc); }
    .cal-legend { display: flex; gap: 14px; flex-wrap: wrap; font-family: var(--f); font-size: 10px; color: var(--mut); }
    @media (max-width: 560px) { .cal-cell { min-height: 44px; } .cal-cell .cal-num { font-size: 12px; } }
    /* Dev: General Dashboard + dashboard section AKP/Pentadbir & Staff/Guru */
    .sys-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 10px; margin-top: 10px; }
    .sys-card { border: 1px solid var(--line); background: var(--bg); padding: 10px 12px; }
    .sys-name { font-family: var(--f); font-size: 11px; text-transform: uppercase; color: var(--mut); margin-bottom: 4px; }
    .sys-dot { width: 10px; height: 10px; display: inline-block; margin-right: 6px; background: #3a3a36; border: 1px solid var(--line); vertical-align: middle; }
    .sys-dot.ok { background: var(--ok); }
    .sys-dot.warn { background: var(--warn); }
    .sys-dot.err { background: var(--acc); }
    .sys-dot.idle { background: #3a3a36; }
    .sys-status { font-family: var(--f); font-weight: 700; font-size: 13px; margin: 2px 0; }
    .st-ok { color: var(--ok); } .st-warn { color: var(--warn); } .st-err { color: var(--acc); } .st-idle { color: var(--mut); }
    .sys-metric { font-family: var(--f); font-weight: 700; font-size: 15px; margin: 4px 0 2px; word-break: break-word; }
    .sys-detail { font-size: 11px; color: var(--mut); line-height: 1.5; }
    .sys-card button { margin-top: 8px; width: 100%; }
    .sys-legend { display: flex; gap: 14px; flex-wrap: wrap; font-family: var(--f); font-size: 10px; color: var(--mut); margin-top: 10px; }
    /* Laporan Penuh (Admin tab 05) */
    .rep-controls { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; margin-bottom: 12px; }
    .rep-preview { max-height: 560px; overflow: auto; border: 1px solid var(--line); background: var(--bg); }
    .report-sheet { padding: 16px; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .report-sheet h2 { text-transform: none; font-family: var(--sans); font-size: 19px; margin: 2px 0 4px; }
    .report-sheet table { font-size: 11px; }
    .report-sheet th, .report-sheet td { padding: 5px 6px; }
    .rep-matrix td, .rep-matrix th { text-align: center; min-width: 24px; }
    .rep-matrix td.lft, .rep-matrix th.lft { text-align: left; min-width: 170px; }
    .rep-logo { height: 62px; width: auto; background: #fff; padding: 4px; border: 1px solid var(--line); }
    .rep-head { display: flex; gap: 14px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }
    .rep-meta { font-family: var(--f); font-size: 11px; color: var(--mut); margin-bottom: 10px; line-height: 1.7; }
    .rc-hadir { background: #dcfce7 !important; color: #14532d; }
    .rc-lewat { background: #fef3c7 !important; color: #78350f; }
    .rc-khas { background: #dbeafe !important; color: #1e3a8a; }
    .rc-tiada { background: #fee2e2 !important; color: #7f1d1d; }
    .rc-weekend { background: var(--sf2); color: var(--mut); }
    #print-report-area { display: none; }
    @media print {
      body.printing-report .w, body.printing-report .modal-bg, body.printing-report #toast-box { display: none !important; }
      body.printing-report { background: #ffffff !important; }
      body.printing-report #print-report-area { display: block !important; visibility: visible !important; }
      body.printing-report #print-report-area * { visibility: visible !important; }
      @page lap { size: A4 landscape; margin: 9mm; }
      #print-report-area .report-sheet { page: lap; padding: 0; }
    }
"""
    html = rep(html, "    .hidden { display: none !important; }",
               "    .hidden { display: none !important; }" + extra_css, "extra-css")

    # ---------- 5. Banner QR dalam portal staff ----------
    html = rep(html, "      <!-- Pemilihan Identiti Guru / AKP (Apabila dalam Mod Simulasi/Tempatan) -->",
               '      <div class="box hidden" id="qr-banner" style="border-left:4px solid var(--ok);">\n'
               '        <strong class="mono">MOD QR AKTIF</strong> <span id="qr-banner-text" class="mut"></span>\n'
               '      </div>\n\n'
               "      <!-- Pemilihan Identiti Guru / AKP (Apabila dalam Mod Simulasi/Tempatan) -->",
               "qr-banner")

    # ---------- 6. Pecahan status + trend 7 hari dalam Admin Monitor ----------
    monitor_anchor = ('        <div class="box">\n'
                      '          <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:10px;flex-wrap:wrap;">')
    breakdown_box = (
        '        <div class="box">\n'
        '          <div class="box-head"><strong class="mono">PECAHAN STATUS &amp; TREND 7 HARI</strong>'
        '<span class="mono mut" style="font-size:11px;" id="adm-trend-meta">-</span></div>\n'
        '          <div id="adm-breakdown"></div>\n'
        '          <div id="adm-trend" class="mono mut" style="font-size:11px;margin-top:8px;line-height:1.8;"></div>\n'
        '        </div>\n\n')
    html = rep(html, monitor_anchor, breakdown_box + monitor_anchor, "breakdown-box")

    # ---------- 7. Import fail CSV dalam Direktori ----------
    html = rep(html,
               '            <div class="g2" style="gap:8px;">\n'
               '              <button type="button" class="primary" onclick="processBulkCSV()">IMPORT CSV PUKAL</button>',
               '            <div class="fld">\n'
               '              <label>Atau Pilih Fail CSV Daripada Peranti</label>\n'
               '              <input type="file" id="bulk-file" accept=".csv,text/csv" onchange="importBulkFile(event)" />\n'
               '            </div>\n'
               '            <div class="g2" style="gap:8px;">\n'
               '              <button type="button" class="primary" onclick="processBulkCSV()">IMPORT CSV PUKAL</button>',
               "bulk-file-input")

    # ---------- 8. CMS: masa PTG berdasingan ----------
    html = rep(html,
               '                <div class="fld">\n'
               '                  <label>Waktu Pulang Rasmi</label>\n'
               '                  <input type="time" id="cms-time-out" value="14:30" required />\n'
               '                </div>\n'
               '              </div>\n'
               '              <button type="submit" class="primary" style="width:100%;">SIMPAN TETAPAN CMS</button>',
               '                <div class="fld">\n'
               '                  <label>Waktu Pulang Rasmi (PG)</label>\n'
               '                  <input type="time" id="cms-time-out" value="14:30" required />\n'
               '                </div>\n'
               '              </div>\n'
               '              <div class="g2" style="gap:8px;">\n'
               '                <div class="fld">\n'
               '                  <label>Waktu Masuk Rasmi (PTG) — sahkan dengan pentadbir</label>\n'
               '                  <input type="time" id="cms-time-in-ptg" value="12:30" required />\n'
               '                </div>\n'
               '                <div class="fld">\n'
               '                  <label>Waktu Pulang Rasmi (PTG)</label>\n'
               '                  <input type="time" id="cms-time-out-ptg" value="18:30" required />\n'
               '                </div>\n'
               '              </div>\n'
               '              <p class="mut" style="font-size:11px;">Guru PTG (41 orang) dinilai Lewat berdasarkan waktu PTG di atas — bukan 07:30 AM. PPKI (12 orang, semuanya sesi PG) guna waktu PG.</p>\n'
               '              <div class="mono" id="cms-pol-summary" style="font-size:12px;margin-bottom:12px;"></div>\n'
               '              <button type="submit" class="primary" style="width:100%;">SIMPAN TETAPAN CMS</button>',
               "cms-ptg-fields")

    # ---------- 9. Poster QR dalam tab CMS ----------
    qr_section = """
        <div class="box" id="printable-qr-poster">
          <div class="box-head">
            <strong class="mono">POSTER QR DAFTAR KEHADIRAN (SKGD)</strong>
            <span class="bdg ok">BOLEH CETAK</span>
          </div>
          <h3 style="color:var(--fg);font-size:16px;">SMK JUGRA (BEA1066)</h3>
          <p class="mut" style="font-size:12px;">Imbas kod di bawah dengan kamera telefon, kemudian pilih nama &amp; sahkan rekod kehadiran.</p>
          <div id="qr-canvas-box"><span class="mono mut" style="font-size:12px;color:#333;">QR dimuatkan di sini…</span></div>
          <div class="mono" id="qr-url-text" style="font-size:11px;word-break:break-all;"></div>
          <div class="mono" style="font-size:11px;margin-top:6px;">TOKEN: <strong id="qr-token-text">-</strong></div>
        </div>
        <div class="ct" style="margin-bottom:12px;">
          <button type="button" onclick="renderQRPoster()">[MUAT SEMULA QR]</button>
          <button type="button" onclick="regenerateQRToken()">[JANA TOKEN BAHARU]</button>
          <button type="button" class="primary" onclick="printQRPoster()">[CETAK POSTER]</button>
        </div>
        <p class="mut" style="font-size:11px;margin-bottom:16px;">Token QR menghalang imbasan lama disalahgunakan. Pustaka QR dimuatkan sekali secara lazy-load sahaja apabila poster dibuka; tanpa internet, URL penuh tetap dipaparkan untuk ditaip/dikongsi. Hostkan fail ini di HTTPS untuk QR berfungsi pada telefon warga.</p>
"""
    html = rep(html,
               "      </section>\n\n      <!-- MODUL ADMIN 04: LAPOR INSIDEN KE DEVELOPER -->",
               qr_section + "      </section>\n\n      <!-- MODUL ADMIN 04: LAPOR INSIDEN KE DEVELOPER -->",
               "qr-poster-section")

    # ---------- 10. Benam Code.gs penuh (bukan stub) ----------
    codegs_block = '<script type="text/plain" id="codegs-plain">\n' + codegs.rstrip() + "\n</script>\n\n"
    anchor_core = "  <!-- =====================================================================\n       CORE ENGINE SCRIPT"
    if anchor_core not in html:
        fail("anchor CORE ENGINE SCRIPT tidak ditemui")
    html = html.replace(anchor_core, codegs_block + anchor_core, 1)

    # ---------- 11. JavaScript: tampalan fungsi demi fungsi ----------
    # 11a CMS defaults PTG + qrToken
    html = rep(html, "        announcementDate: '11/12/2026'\n      },",
               "        announcementDate: '11/12/2026',\n"
               "        officialTimeInPTG: '12:30',\n"
               "        officialTimeOutPTG: '18:30',\n"
               "        qrToken: 'JUGRA-2026-A1'\n      },",
               "cms-default-ptg")
    # 11b state swStatus
    html = rep(html, "      pollTimer: null\n    };",
               "      pollTimer: null,\n      swStatus: 'BELUM DIPERIKSA'\n    };",
               "state-swstatus")
    # 11c init pada DOMContentLoaded
    html = rep(html,
               "      document.getElementById('adm-filter-date').value = today;\n\n      populateStaffSelector();",
               "      document.getElementById('adm-filter-date').value = today;\n\n      initHashRoute();\n      initQrParams();\n      registerServiceWorker();\n      populateStaffSelector();",
               "init-calls")
    # 11d migrasi users: seed baharu menang, email/role tempatan dikekalkan
    html = rep(html,
               "      const savedUsers = localStorage.getItem(KEYS.USERS);\n"
               "      state.users = savedUsers ? JSON.parse(savedUsers) : JSON.parse(JSON.stringify(OFFICIAL_SMK_JUGRA_STAFF));\n"
               "      if (!savedUsers) localStorage.setItem(KEYS.USERS, JSON.stringify(state.users));",
               "      const savedUsers = localStorage.getItem(KEYS.USERS);\n"
               "      const seedUsers = JSON.parse(JSON.stringify(OFFICIAL_SMK_JUGRA_STAFF));\n"
               "      if (savedUsers) {\n"
               "        // Migrasi: data induk baharu (nama/jawatan/sesi/PPKI) sentiasa menang;\n"
               "        // email & peranan yang disimpan tempatan dikekalkan mengikut ID. Rekod\n"
               "        // baharu ditambah admin tempatan (di luar 130 induk) juga dikekalkan.\n"
               "        const byId = {};\n"
               "        JSON.parse(savedUsers).forEach(u => { if (u && u.id) byId[u.id] = u; });\n"
               "        state.users = seedUsers.map(u => byId[u.id] ? { ...u, email: byId[u.id].email || '', role: byId[u.id].role || u.role } : u);\n"
               "        JSON.parse(savedUsers).forEach(u => { if (u && u.id && !seedUsers.some(s => s.id === u.id)) state.users.push(u); });\n"
               "      } else {\n"
               "        state.users = seedUsers;\n"
               "      }\n"
               "      localStorage.setItem(KEYS.USERS, JSON.stringify(state.users));",
               "users-migration")
    # 11e hash routing
    html = rep(html, "    function enterWorkspace(ws) {\n      state.workspace = ws;",
               "    function enterWorkspace(ws) {\n      state.workspace = ws;\n"
               "      try { history.replaceState(null, '', '#view-' + ws); } catch (e) { /* file:// */ }",
               "hash-route")
    # 11f selepas login OAuth: tarik data GAS dan gabung
    html = rep(html, "        const roleMap = { teacher: 'staff', admin: 'admin', developer: 'dev' };",
               "        try {\n"
               "          const wsData = await callGAS('FETCH_WORKSPACE_DATA', {});\n"
               "          if (wsData) {\n"
               "            if (Array.isArray(wsData.users) && wsData.users.length) {\n"
               "              state.users = wsData.users.map(u => ({\n"
               "                id: u.id, name: u.name || '', email: u.email || '', role: u.role || 'teacher',\n"
               "                position: u.position || '',\n"
               "                category: u.category || (String(u.id).startsWith('A') ? 'AKP' : 'GURU'),\n"
               "                session: u.session || 'PG', ppki: !!u.ppki\n"
               "              }));\n"
               "            }\n"
               "            if (Array.isArray(wsData.attendance) && wsData.attendance.length) {\n"
               "              state.attendance = wsData.attendance.map(a => ({\n"
               "                recordId: a.recordId, email: a.email || '', date: a.date,\n"
               "                staffId: (state.users.find(x => (x.email || '').toLowerCase() === String(a.email || '').toLowerCase()) || {}).id || '',\n"
               "                checkIn: a.checkIn || '', checkOut: a.checkOut || '', status: a.status, remark: a.remark || '', synced: true\n"
               "              }));\n"
               "            }\n"
               "            if (wsData.cms) state.cms = { ...state.cms, ...wsData.cms };\n"
               "            saveLocalStore();\n"
               "          }\n"
               "        } catch (syncErr) {\n"
               "          logTelemetry('SYNC', 'FETCH_WORKSPACE_DATA', 'ERROR', syncErr.message);\n"
               "        }\n"
               "        const roleMap = { teacher: 'staff', admin: 'admin', developer: 'dev' };",
               "oauth-merge-workspace")
    # 11g helpers baharu: polisi sesi, sync GAS, parser CSV
    helpers = r'''
    function sessionPolicy(u) {
      if (u && u.session === 'PTG') {
        return { in: state.cms.officialTimeInPTG || '12:30', out: state.cms.officialTimeOutPTG || '18:30', label: 'PTG' };
      }
      return { in: state.cms.officialTimeIn || '07:30', out: state.cms.officialTimeOut || '14:30', label: (u && u.ppki) ? 'PPKI (PG)' : 'PG' };
    }

    // Hantar satu aksi ke GAS jika dikonfigurasi. Mod tempatan: pulang true (tiada ralat).
    async function syncToGas(action, payload) {
      if (!state.gasUrl || !state.idToken) return true;
      try {
        await callGAS(action, payload || {});
        return true;
      } catch (err) {
        logTelemetry('SYNC', 'GAS_' + action, 'ERROR', err.message);
        toast('Amaran: rekod hanya disimpan tempatan — sync GAP gagal (' + action + ').', true);
        return false;
      }
    }

    // Parser satu baris CSV termasuk medan berpetik dengan koma di dalamnya.
    function parseCSVLine(line) {
      const out = [];
      let cur = '', inQuotes = false;
      for (let i = 0; i < line.length; i++) {
        const ch = line[i];
        if (inQuotes) {
          if (ch === '"') {
            if (line[i + 1] === '"') { cur += '"'; i++; } else { inQuotes = false; }
          } else { cur += ch; }
        } else if (ch === '"') { inQuotes = true; }
        else if (ch === ',') { out.push(cur.trim()); cur = ''; }
        else { cur += ch; }
      }
      out.push(cur.trim());
      return out;
    }

'''
    html = rep(html, "    // --- STAFF / GURU WORKSPACE LOGIC ---",
               helpers + "    // --- STAFF / GURU WORKSPACE LOGIC ---", "js-helpers")
    # 11h paparan polisi mengikut sesi staff aktif
    html = rep(html,
               "      document.getElementById('staff-active-meta').textContent = `${u.id} • ${u.position} • SESI ${u.session}`;",
               "      const pol = sessionPolicy(u);\n"
               "      document.getElementById('staff-active-meta').textContent = `${u.id} • ${u.position} • SESI ${pol.label}`;\n"
               "      document.getElementById('staff-pol-in').textContent = pol.in;\n"
               "      document.getElementById('staff-pol-out').textContent = pol.out;",
               "staff-policy-display")
    # 11i check-in async + polisi sesi + sync
    html = rep(html, "    function doStaffCheckIn() {", "    async function doStaffCheckIn() {", "checkin-async")
    html = rep(html, "      const isLate = nowTime > (state.cms.officialTimeIn || '07:30');",
               "      const isLate = nowTime > sessionPolicy(u).in;", "checkin-policy")
    html = rep(html,
               "        remark\n      });\n      saveLocalStore();\n      document.getElementById('staff-remark-input').value = '';\n      logTelemetry('STAFF_ACTION', 'CHECK_IN',",
               "        remark,\n        synced: false\n      });\n      saveLocalStore();\n"
               "      const recIn = state.attendance[state.attendance.length - 1];\n"
               "      recIn.synced = await syncToGas('TEACHER_CHECK_IN', { remark });\n"
               "      saveLocalStore();\n"
               "      document.getElementById('staff-remark-input').value = '';\n"
               "      logTelemetry('STAFF_ACTION', 'CHECK_IN',",
               "checkin-sync")
    # 11j check-out async + sync
    html = rep(html, "    function doStaffCheckOut() {", "    async function doStaffCheckOut() {", "checkout-async")
    html = rep(html,
               "      if (remark) rec.remark = rec.remark ? `${rec.remark} | Keluar: ${remark}` : remark;\n\n      saveLocalStore();",
               "      if (remark) rec.remark = rec.remark ? `${rec.remark} | Keluar: ${remark}` : remark;\n"
               "      rec.synced = await syncToGas('TEACHER_CHECK_OUT', { remark });\n"
               "      saveLocalStore();",
               "checkout-sync")
    # 11k status khas async + sync
    html = rep(html, "    function submitStaffSpecialStatus(e) {", "    async function submitStaffSpecialStatus(e) {", "leave-async")
    html = rep(html,
               "      saveLocalStore();\n      document.getElementById('leave-remark').value = '';",
               "      await syncToGas('TEACHER_SUBMIT_LEAVE', { date, status, remark });\n"
               "      saveLocalStore();\n      document.getElementById('leave-remark').value = '';",
               "leave-sync")
    # 11l admin monitor: simpan senarai tertapis untuk eksport + pecahan/trend
    html = rep(html, "      const tbody = document.getElementById('adm-monitor-tbody');",
               "      window._admFiltered = filtered;\n      const tbody = document.getElementById('adm-monitor-tbody');",
               "adm-filtered-cache")
    breakdown_js = r'''
      // Pecahan status + trend 7 hari (ciri dashboard SKGD, tanpa Chart.js)
      const totalU = Math.max(1, state.users.length);
      const pct = n => Math.round((n / totalU) * 100);
      const bd = document.getElementById('adm-breakdown');
      if (bd) {
        bd.innerHTML =
          '<div class="bar-row"><span>HADIR</span><div class="bar-track"><div class="bar-fill" style="width:' + pct(present) + '%"></div></div><span>' + present + ' (' + pct(present) + '%)</span></div>' +
          '<div class="bar-row"><span>LEWAT</span><div class="bar-track"><div class="bar-fill warn" style="width:' + pct(late) + '%"></div></div><span>' + late + ' (' + pct(late) + '%)</span></div>' +
          '<div class="bar-row"><span>KURSUS/CUTI</span><div class="bar-track"><div class="bar-fill info" style="width:' + pct(official) + '%"></div></div><span>' + official + ' (' + pct(official) + '%)</span></div>' +
          '<div class="bar-row"><span>BELUM REKOD</span><div class="bar-track"><div class="bar-fill err" style="width:' + pct(absent) + '%"></div></div><span>' + absent + ' (' + pct(absent) + '%)</span></div>';
      }
      const trendEl = document.getElementById('adm-trend');
      if (trendEl) {
        const parts = [];
        for (let d = 6; d >= 0; d--) {
          const dd = new Date(date + 'T00:00:00');
          dd.setDate(dd.getDate() - d);
          const ds = dd.toISOString().split('T')[0];
          const day = state.attendance.filter(a => a.date === ds);
          const h = day.filter(a => a.status === 'Hadir').length;
          const l = day.filter(a => a.status === 'Lewat').length;
          parts.push(ds + ': Hadir ' + h + ' · Lewat ' + l);
        }
        trendEl.innerHTML = '7 HARI TERAKHIR — ' + parts.join(' &nbsp;|&nbsp; ');
        const meta = document.getElementById('adm-trend-meta');
        if (meta) meta.textContent = 'TARIKH: ' + date + ' · SUMBER: ' + (state.gasUrl && state.idToken ? 'GAS + TEMPATAN' : 'TEMPATAN');
      }
'''
    html = rep(html,
               "      `).join('');\n    }\n\n    function openOverrideModal(staffId) {",
               "      `).join('');" + breakdown_js + "    }\n\n    function openOverrideModal(staffId) {",
               "adm-breakdown-js")
    # 11m override: checkIn ikut polisi sesi + sync GAS
    html = rep(html, "    function submitAdminOverride(e) {", "    async function submitAdminOverride(e) {", "override-async")
    html = rep(html, "          checkIn: status === 'Hadir' ? state.cms.officialTimeIn : '',",
               "          checkIn: status === 'Hadir' ? (u ? sessionPolicy(u).in : state.cms.officialTimeIn) : '',",
               "override-checkin-policy")
    html = rep(html,
               "      logTelemetry('ADMIN_ACTION', 'OVERRIDE_ATTENDANCE',",
               "      await syncToGas('ADMIN_SET_ATTENDANCE', { staffId, email: u?.email || '', date, status, remark, checkIn: status === 'Hadir' ? (u ? sessionPolicy(u).in : '') : '' });\n"
               "      logTelemetry('ADMIN_ACTION', 'OVERRIDE_ATTENDANCE',",
               "override-sync")
    # 11n editor direktori: set kategori/sesi termasuk PPKI
    html = rep(html, "      document.getElementById('dir-pos').value = u.position || '';",
               "      document.getElementById('dir-pos').value = u.position || '';\n"
               "      document.getElementById('dir-cat').value = u.ppki ? 'GURU|PPKI' : (u.category + '|' + (u.session || 'PG'));",
               "dir-edit-cat")
    # 11o saveUserRecord: pecah kategori/sesi/PPKI dengan betul + sync
    html = rep(html, "    function saveUserRecord(e) {", "    async function saveUserRecord(e) {", "saveuser-async")
    html = rep(html, "      const [category, session] = document.getElementById('dir-cat').value.split('|');",
               "      const [category, rawSession] = document.getElementById('dir-cat').value.split('|');\n"
               "      const session = rawSession === 'PPKI' ? 'PG' : rawSession;\n"
               "      const ppki = rawSession === 'PPKI';",
               "saveuser-session")
    html = rep(html, "        state.users[idx] = { ...state.users[idx], name, email, role, position, category, session };",
               "        state.users[idx] = { ...state.users[idx], name, email, role, position, category, session, ppki };",
               "saveuser-update-ppki")
    html = rep(html, "        state.users.push({ id, name, email, role, position, category, session, ppki: session === 'PPKI' });",
               "        state.users.push({ id, name, email, role, position, category, session, ppki });",
               "saveuser-push-ppki")
    html = rep(html,
               "      logTelemetry('ADMIN_ACTION', 'SAVE_DIRECTORY_USER',",
               "      await syncToGas('ADMIN_SAVE_USER', { id, name, email, role, position, category, session, ppki });\n"
               "      logTelemetry('ADMIN_ACTION', 'SAVE_DIRECTORY_USER',",
               "saveuser-sync")
    # 11p processBulkCSV ditulis semula (parser betul + sokong semua lajur + sync)
    bulk_fn = r'''async function processBulkCSV() {
      const raw = document.getElementById('bulk-csv-input').value.trim();
      if (!raw) return toast('Sila tampal baris CSV dahulu.', true);
      const lines = raw.split(/\r?\n/).filter(l => l.trim() !== '');
      let updated = 0, skipped = 0;
      const changed = [];
      lines.forEach(line => {
        const cols = parseCSVLine(line);
        const id = (cols[0] || '').toUpperCase().trim();
        if (id === 'ID' || id === 'ID_SISTEM') return; // baris header
        const email = (cols[1] || '').toLowerCase().trim();
        const u = state.users.find(x => x.id === id);
        if (u && email.includes('@')) {
          u.email = email;
          if (cols[2]) u.name = cols[2].toUpperCase();
          if (cols[3]) u.role = cols[3].toLowerCase();
          if (cols[4]) u.position = cols[4];
          updated++;
          changed.push({ id: u.id, email: u.email, name: u.name, role: u.role, position: u.position, category: u.category, session: u.session, ppki: !!u.ppki });
        } else { skipped++; }
      });
      saveLocalStore();
      document.getElementById('bulk-csv-input').value = '';
      if (changed.length) await syncToGas('ADMIN_BULK_SAVE_USERS', { users: changed });
      logTelemetry('ADMIN_ACTION', 'BULK_CSV_IMPORT', 'SUCCESS', 'Kemas kini pukal ' + updated + ' rekod Gmail' + (skipped ? ' (' + skipped + ' baris dilangkau)' : ''));
      toast(updated + ' rekod Gmail berjaya dikemas kini.' + (skipped ? ' ' + skipped + ' baris dilangkau (ID tiada / email tidak sah).' : ''));
      renderDirectoryTable();
    }

    function importBulkFile(event) {
      const f = event.target.files && event.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        document.getElementById('bulk-csv-input').value = String(reader.result || '');
        processBulkCSV();
      };
      reader.readAsText(f);
    }

'''
    _bulk_repl = bulk_fn + "    function exportUsersTemplateCSV"
    bulk_new, n_bulk = re.subn(r"    function processBulkCSV\(\) \{.*?\n    \}\n\n    function exportUsersTemplateCSV", lambda m: _bulk_repl, html, flags=re.S)
    if n_bulk != 1:
        fail(f"[bulk-csv] penggantian gagal ({n_bulk})")
    html = bulk_new
    # 11q eksport templat Users: sertakan category/session/ppki
    html = rep(html, "      const headers = ['id', 'email', 'name', 'role', 'position', 'createdAt'];",
               "      const headers = ['id', 'email', 'name', 'role', 'position', 'createdAt', 'category', 'session', 'ppki'];",
               "users-export-headers")
    html = rep(html, "          nowIso\n        ].join(','));",
               "          nowIso,\n          u.category || '',\n          u.session || '',\n          u.ppki ? 'TRUE' : 'FALSE'\n        ].join(','));",
               "users-export-row")
    # 11r eksport CSV kehadiran: ikut penapis semasa
    export_fn = r'''function exportCSV() {
      const date = document.getElementById('adm-filter-date').value || getTodayISO();
      const items = window._admFiltered && window._admFiltered.length ? window._admFiltered
        : state.users.map(u => ({ ...u, rec: state.attendance.find(x => x.staffId === u.id && x.date === date), status: (state.attendance.find(x => x.staffId === u.id && x.date === date) || {}).status || 'Belum Direkod' }));
      const headers = ['ID', 'Nama', 'Jawatan', 'Kategori', 'Sesi', 'PPKI', 'Tarikh', 'Masuk', 'Keluar', 'Status', 'Catatan'];
      const rows = [headers.join(',')];
      items.forEach(u => {
        const r = u.rec;
        rows.push([
          u.id,
          '"' + String(u.name).replace(/"/g, '""') + '"',
          '"' + String(u.position).replace(/"/g, '""') + '"',
          u.category,
          u.session,
          u.ppki ? 'TRUE' : 'FALSE',
          date,
          (r && r.checkIn) || '-',
          (r && r.checkOut) || '-',
          (r && r.status) || 'Belum Direkod',
          '"' + String((r && r.remark) || '').replace(/"/g, '""') + '"'
        ].join(','));
      });
      triggerDownload(rows.join('\n'), 'Laporan_Kehadiran_SMK_Jugra_' + date + '.csv', 'text/csv;charset=utf-8;');
      logTelemetry('ADMIN_ACTION', 'EXPORT_ATTENDANCE_CSV', 'SUCCESS', 'Eksport CSV ' + items.length + ' baris untuk ' + date + ' (ikut penapis)');
    }

'''
    _exp_repl = export_fn + "    // --- CMS LOGIC ---"
    export_new, n_exp = re.subn(r"    function exportCSV\(\) \{.*?\n    \}\n\n    // --- CMS LOGIC ---", lambda m: _exp_repl, html, flags=re.S)
    if n_exp != 1:
        fail(f"[export-csv] penggantian gagal ({n_exp})")
    html = export_new
    # 11s CMS hydrate/save + sync
    html = rep(html,
               "      document.getElementById('cms-time-out').value = state.cms.officialTimeOut;",
               "      document.getElementById('cms-time-out').value = state.cms.officialTimeOut;\n"
               "      document.getElementById('cms-time-in-ptg').value = state.cms.officialTimeInPTG || '12:30';\n"
               "      document.getElementById('cms-time-out-ptg').value = state.cms.officialTimeOutPTG || '18:30';",
               "cms-hydrate-ptg")
    html = rep(html, "    function saveCMSConfig(e) {", "    async function saveCMSConfig(e) {", "cmssave-async")
    html = rep(html, "      state.cms.officialTimeOut = document.getElementById('cms-time-out').value;",
               "      state.cms.officialTimeOut = document.getElementById('cms-time-out').value;\n"
               "      state.cms.officialTimeInPTG = document.getElementById('cms-time-in-ptg').value;\n"
               "      state.cms.officialTimeOutPTG = document.getElementById('cms-time-out-ptg').value;",
               "cmssave-ptg")
    html = rep(html, "      logTelemetry('ADMIN_CMS', 'UPDATE_CONFIG',",
               "      await syncToGas('ADMIN_SAVE_CMS_CONFIG', { schoolName: state.cms.schoolName, schoolCode: state.cms.schoolCode, officialTimeIn: state.cms.officialTimeIn, officialTimeOut: state.cms.officialTimeOut, officialTimeInPTG: state.cms.officialTimeInPTG, officialTimeOutPTG: state.cms.officialTimeOutPTG, qrToken: state.cms.qrToken });\n"
               "      logTelemetry('ADMIN_CMS', 'UPDATE_CONFIG',",
               "cmssave-sync")
    html = rep(html, "    function publishCMSAnnouncement(e) {", "    async function publishCMSAnnouncement(e) {", "cmspub-async")
    html = rep(html, "      logTelemetry('ADMIN_CMS', 'PUBLISH_ANNOUNCEMENT',",
               "      await syncToGas('ADMIN_PUBLISH_ANNOUNCEMENT', { announcementTitle: state.cms.announcementTitle, announcementBody: state.cms.announcementBody });\n"
               "      logTelemetry('ADMIN_CMS', 'PUBLISH_ANNOUNCEMENT',",
               "cmspub-sync")
    # 11t telemetry: hantar ke GAS secara selamat (tanpa rekursi) bila dilog masuk
    html = rep(html,
               "      if (state.workspace === 'dev') renderDevTelemetry();\n    }",
               "      if (state.workspace === 'dev') renderDevTelemetry();\n"
               "      if (category !== 'SYNC' && state.gasUrl && state.idToken && !window._telSyncing) {\n"
               "        window._telSyncing = true;\n"
               "        callGAS('RECORD_TELEMETRY', { category, eventName, outcome, details })\n"
               "          .catch(() => { /* kegagalan senyap: log tempatan kekal sebagai bukti */ })\n"
               "          .finally(() => { window._telSyncing = false; });\n"
               "      }\n"
               "    }",
               "telemetry-gas-hook")
    # 11u pull telemetry: petakan bentuk Sheets kepada bentuk tempatan
    html = rep(html, "          state.telemetry = remoteLogs;",
               "          state.telemetry = remoteLogs.map(l => ({\n"
               "            logId: l.logId || ('LOG-' + Date.now()), timestamp: l.timestamp || new Date().toISOString(),\n"
               "            actor: l.actorEmail || l.actor || l.actorRole || 'GAS', category: l.category || 'REMOTE',\n"
               "            eventName: l.eventName || '-', outcome: l.outcome || 'SUCCESS', details: String(l.details || ''), userAgent: ''\n"
               "          }));",
               "telemetry-pull-map")
    # 11v diagnostik diperluas
    diag_fn = r'''function renderDiagnostics() {
      document.getElementById('diag-proto').textContent = location.protocol.toUpperCase();
      document.getElementById('diag-sw').textContent = state.swStatus;
      const bytes = new Blob([JSON.stringify(state.users)]).size;
      document.getElementById('diag-staff-bytes').textContent = (bytes / 1024).toFixed(1) + ' KB';

      document.getElementById('diag-dump').textContent = JSON.stringify({
        schoolCode: state.cms.schoolCode,
        totalUsersLoaded: state.users.length,
        guruCount: state.users.filter(u => u.category === 'GURU').length,
        akpCount: state.users.filter(u => u.category === 'AKP').length,
        sesiPG: state.users.filter(u => u.session === 'PG').length,
        sesiPTG: state.users.filter(u => u.session === 'PTG').length,
        ppkiCount: state.users.filter(u => u.ppki).length,
        attendanceRecordsCount: state.attendance.length,
        pendingSyncCount: state.attendance.filter(a => a.synced === false).length,
        telemetryEventsCount: state.telemetry.length,
        gasEndpointConfigured: Boolean(state.gasUrl),
        oauthClientIdConfigured: Boolean(state.clientId),
        polisiPG: state.cms.officialTimeIn + ' - ' + state.cms.officialTimeOut,
        polisiPTG: (state.cms.officialTimeInPTG || '12:30') + ' - ' + (state.cms.officialTimeOutPTG || '18:30'),
        serviceWorker: state.swStatus,
        storageBytes: {
          users: (localStorage.getItem(KEYS.USERS) || '').length,
          attendance: (localStorage.getItem(KEYS.ATTENDANCE) || '').length,
          cms: (localStorage.getItem(KEYS.CMS) || '').length,
          telemetry: (localStorage.getItem(KEYS.TELEMETRY) || '').length
        }
      }, null, 2);
    }

'''
    _diag_repl = diag_fn + "    function resetAllLocalState"
    diag_new, n_diag = re.subn(r"    function renderDiagnostics\(\) \{.*?\n    \}\n\n    function resetAllLocalState", lambda m: _diag_repl, html, flags=re.S)
    if n_diag != 1:
        fail(f"[diagnostics] penggantian gagal ({n_diag})")
    html = diag_new
    # 11w reset: papar semula workspace semasa selepas padam
    html = rep(html, "      toast('Rekod kehadiran & log telemetri tempatan ditetapkan semula.');",
               "      toast('Rekod kehadiran & log telemetri tempatan ditetapkan semula.');\n"
               "      if (state.workspace === 'staff') renderStaffView();\n"
               "      if (state.workspace === 'admin') renderAdminMonitor();\n"
               "      if (state.workspace === 'dev') renderDevTelemetry();",
               "reset-rerender")
    # 11x Code.gs: guna blok teks penuh, bukan stub CODE_GS_TEMPLATE
    _codegs_repl = (
        "    // --- CODE.GS SOURCE (blok teks penuh di atas — sama dengan fail Code.gs) ---\n"
        "    function getCodeGsText() {\n"
        "      const el = document.getElementById('codegs-plain');\n"
        "      return ((el && el.textContent) || '').replace(/^\\n+/, '').replace(/\\s+$/, '') + '\\n';\n"
        "    }\n"
        "    function renderCodeGsSource() {\n"
        "      document.getElementById('codegs-source').textContent = getCodeGsText();\n"
        "    }")
    codegs_new, n_code = re.subn(
        r"    // --- CODE\.GS SOURCE GENERATOR ---\n    const CODE_GS_TEMPLATE = `.*?`;\n\n    function renderCodeGsSource\(\) \{\n      document\.getElementById\('codegs-source'\)\.textContent = CODE_GS_TEMPLATE;\n    \}",
        lambda m: _codegs_repl,
        html, flags=re.S)
    if n_code != 1:
        fail(f"[codegs-stub] penggantian gagal ({n_code})")
    html = codegs_new
    html = rep(html, "      navigator.clipboard.writeText(CODE_GS_TEMPLATE);",
               "      navigator.clipboard.writeText(getCodeGsText()).catch(() => {});", "codegs-copy")
    html = rep(html, "      triggerDownload(CODE_GS_TEMPLATE, 'Code.gs', 'text/javascript;charset=utf-8;');",
               "      triggerDownload(getCodeGsText(), 'Code.gs', 'text/javascript;charset=utf-8;');", "codegs-download")

    # 11y QR poster + hash route + service worker (fungsi baharu)
    qr_js = r'''
    let _qrLibLoading = false;
    function renderQRPoster() {
      const token = state.cms.qrToken || 'JUGRA-2026-A1';
      const base = location.href.split('#')[0].split('?')[0];
      const url = base + '?t=' + encodeURIComponent(token) + '&id=' + encodeURIComponent(state.activeStaffId || '');
      const urlEl = document.getElementById('qr-url-text');
      const tokEl = document.getElementById('qr-token-text');
      const box = document.getElementById('qr-canvas-box');
      if (urlEl) urlEl.textContent = url;
      if (tokEl) tokEl.textContent = token;
      if (!box) return;
      box.innerHTML = '';
      const draw = () => {
        if (window.QRCode) {
          try { new QRCode(box, { text: url, width: 180, height: 180, colorDark: '#000000', colorLight: '#ffffff', correctLevel: QRCode.CorrectLevel.M }); return true; }
          catch (e) { /* jatuh ke fallback teks */ }
        }
        return false;
      };
      if (draw()) return;
      if (!_qrLibLoading) {
        _qrLibLoading = true;
        const s = document.createElement('script');
        s.src = 'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js';
        s.onload = () => { _qrLibLoading = false; if (!draw()) box.innerHTML = '<span class="mono" style="font-size:12px;color:#333;">Tiada sambungan untuk penjanaan QR.<br/>URL penuh di bawah boleh dikongsi/dicetak.</span>'; };
        s.onerror = () => { _qrLibLoading = false; box.innerHTML = '<span class="mono" style="font-size:12px;color:#333;">Pustaka QR tidak dapat dimuatkan (offline).<br/>URL penuh di bawah boleh dikongsi/dicetak.</span>'; };
        document.head.appendChild(s);
      }
      box.innerHTML = '<span class="mono mut" style="font-size:12px;color:#333;">Menjana QR…</span>';
    }

    function regenerateQRToken(oldToken) {
      const current = oldToken || state.cms.qrToken || 'JUGRA-2026-A1';
      const suffix = Math.random().toString(36).slice(2, 6).toUpperCase();
      state.cms.qrToken = 'JUGRA-2026-' + suffix;
      saveLocalStore();
      logTelemetry('ADMIN_CMS', 'REGENERATE_QR_TOKEN', 'SUCCESS', 'Token QR baharu dijana (menggantikan ' + current + ')');
      toast('Token QR baharu: ' + state.cms.qrToken + ' — poster lama tidak lagi sah.');
      renderQRPoster();
    }

    function printQRPoster() {
      renderQRPoster();
      setTimeout(() => window.print(), 350);
    }

    function initQrParams() {
      const params = new URLSearchParams(location.search);
      const id = params.get('id');
      const t = params.get('t');
      let bannerText = '';
      if (id && state.users.some(u => u.id === id)) {
        state.activeStaffId = id;
        bannerText += 'ID terpilih praset dari QR: ' + id + '. ';
      }
      if (t) {
        bannerText += (t === (state.cms.qrToken || 'JUGRA-2026-A1'))
          ? 'Token QR sah.'
          : 'AMARAN: token QR tidak sepadan dengan token semasa — poster mungkin lama.';
      }
      if (bannerText) {
        const banner = document.getElementById('qr-banner');
        const text = document.getElementById('qr-banner-text');
        if (banner && text) { text.textContent = bannerText; banner.classList.remove('hidden'); }
      }
    }

    function initHashRoute() {
      const map = { '#view-staff': 'staff', '#view-admin': 'admin', '#view-dev': 'dev', '#view-auth': 'auth' };
      const target = map[location.hash];
      if (target && target !== 'auth') enterWorkspace(target);
    }

    function registerServiceWorker() {
      if (!('serviceWorker' in navigator)) { state.swStatus = 'TIDAK DISOKONG'; return; }
      if (location.protocol === 'file:') { state.swStatus = 'N/A (file:// — perlukan HTTP(S))'; return; }
      navigator.serviceWorker.register('sw.js')
        .then(() => { state.swStatus = 'BERDAFTAR'; })
        .catch(() => { state.swStatus = 'GAGAL — hoskan melalui HTTP(S)'; });
    }

'''
    html = rep(html, "    // --- INFRASTRUCTURE CONFIG MODAL ---",
               qr_js + "\n    // --- INFRASTRUCTURE CONFIG MODAL ---", "qr-js-functions")

    # Render QR kali pertama apabila tab CMS dibuka
    html = rep(html, "      if (tab === 'cms') hydrateCMSForm();",
               "      if (tab === 'cms') { hydrateCMSForm(); renderQRPoster(); }", "cms-tab-qr")

    # ---------- 12. Masa 12-jam AM/PM + tarikh penuh BM + Section Takwim ----------
    # 12a Section Takwim dalam portal Staff (sebelum penutup main staff)
    staff_cal = (
        '\n      <div class="box" id="takwim-staff-box">\n'
        '        <div class="box-head">\n'
        '          <strong class="mono">TAKWIM KEHADIRAN</strong>\n'
        '          <span class="mono" id="staff-cal-title" style="font-weight:700;">-</span>\n'
        '        </div>\n'
        '        <div class="ct" style="margin-bottom:6px;">\n'
        '          <button type="button" onclick="takwimNav(-1,\'staff\')">&lt; BULAN LEPAS</button>\n'
        '          <button type="button" onclick="takwimToday(\'staff\')">HARI INI</button>\n'
        '          <button type="button" onclick="takwimNav(1,\'staff\')">BULAN DEPAN &gt;</button>\n'
        '        </div>\n'
        '        <div class="cal-grid" id="staff-cal-grid"></div>\n'
        '        <div class="mono" id="staff-cal-detail" style="font-size:12px;margin-bottom:8px;">Klik mana-mana tarikh untuk lihat rekod anda pada hari itu.</div>\n'
        '        <div class="cal-legend"><span><span class="cal-dot"></span> HADIR</span><span><span class="cal-dot warn"></span> LEWAT</span><span><span class="cal-dot info"></span> CUTI / URUSAN</span><span>Garisan tebal = hari ini</span></div>\n'
        '      </div>')
    html = rep(html,
               '          <tbody id="staff-history-tbody"></tbody>\n        </table>\n      </div>\n    </main>',
               '          <tbody id="staff-history-tbody"></tbody>\n        </table>\n      </div>' + staff_cal + '\n    </main>',
               "takwim-staff-html")
    # 12b Section Takwim dalam Admin Monitor (klik tarikh = tukar tarikh laporan)
    admin_cal = (
        '\n        <div class="box">\n'
        '          <div class="box-head"><strong class="mono">TAKWIM — PILIH TARIKH LAPORAN</strong>'
        '<span class="mono" id="admin-cal-title" style="font-weight:700;">-</span></div>\n'
        '          <div class="ct" style="margin-bottom:6px;">\n'
        '            <button type="button" onclick="takwimNav(-1,\'admin\')">&lt; BULAN LEPAS</button>\n'
        '            <button type="button" onclick="takwimToday(\'admin\')">HARI INI</button>\n'
        '            <button type="button" onclick="takwimNav(1,\'admin\')">BULAN DEPAN &gt;</button>\n'
        '          </div>\n'
        '          <div class="cal-grid" id="admin-cal-grid"></div>\n'
        '          <div class="mono mut" id="admin-cal-note" style="font-size:11px;">Klik mana-mana tarikh untuk menukar tarikh laporan monitor.</div>\n'
        '        </div>')
    html = rep(html,
               '          <div id="adm-trend" class="mono mut" style="font-size:11px;margin-top:8px;line-height:1.8;"></div>\n        </div>\n\n        <div class="box">',
               '          <div id="adm-trend" class="mono mut" style="font-size:11px;margin-top:8px;line-height:1.8;"></div>\n        </div>' + admin_cal + '\n\n        <div class="box">',
               "takwim-admin-html")
    # 12c state kalendar
    html = rep(html, "      swStatus: 'BELUM DIPERIKSA'\n    };",
               "      swStatus: 'BELUM DIPERIKSA',\n      calMonth: null,\n      selectedCalDate: ''\n    };",
               "state-cal")
    # 12d helper format masa 12-jam & tarikh panjang BM (sebelum sessionPolicy)
    fmt_helpers = r'''
    const MONTHS_MS = ['Januari','Februari','Mac','April','Mei','Jun','Julai','Ogos','September','Oktober','November','Disember'];
    const DAYS_MS_LONG = ['Ahad','Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu'];
    const DAYS_MS_MON = ['Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu','Ahad'];
    function pad2(n) { return String(n).padStart(2, '0'); }
    // "07:30" / "07:30:15" (24-jam) -> "07:30 AM" (12-jam). Input kosong -> '-'
    function formatTime12(v) {
      if (!v) return '-';
      if (v instanceof Date) { const h = v.getHours(); return pad2(h % 12 || 12) + ':' + pad2(v.getMinutes()) + ' ' + (h >= 12 ? 'PM' : 'AM'); }
      const p = String(v).split(':');
      const h = parseInt(p[0], 10) || 0;
      return pad2(h % 12 || 12) + ':' + pad2(parseInt(p[1] || '0', 10) || 0) + ' ' + (h >= 12 ? 'PM' : 'AM');
    }
    function formatClock12(d) {
      const x = (d instanceof Date) ? d : new Date(d);
      const h = x.getHours();
      return pad2(h % 12 || 12) + ':' + pad2(x.getMinutes()) + ':' + pad2(x.getSeconds()) + ' ' + (h >= 12 ? 'PM' : 'AM');
    }
    // Tarikh penuh BM: "Jumaat, 11 Disember 2026"
    function formatDateLong(d) {
      const x = (typeof d === 'string') ? new Date(d + 'T00:00:00') : d;
      return DAYS_MS_LONG[x.getDay()] + ', ' + x.getDate() + ' ' + MONTHS_MS[x.getMonth()] + ' ' + x.getFullYear();
    }
    function isoOfDate(d) {
      return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().split('T')[0];
    }

'''
    html = rep(html, "    function sessionPolicy(u) {", fmt_helpers + "    function sessionPolicy(u) {", "format12-helpers")
    # 12e fungsi Takwim
    takwim_js = r'''
    function calDotClassFor(status) {
      if (status === 'Lewat') return ' warn';
      if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'].includes(status)) return ' info';
      return status === 'Hadir' ? '' : ' err';
    }

    function renderAllTakwim() { renderTakwim('staff'); renderTakwim('admin'); }

    function renderTakwim(ctx) {
      const grid = document.getElementById(ctx + '-cal-grid');
      if (!grid) return;
      const todayD = new Date(); todayD.setHours(0, 0, 0, 0);
      const todayISO = isoOfDate(todayD);
      if (!state.calMonth) state.calMonth = new Date(todayD.getFullYear(), todayD.getMonth(), 1);
      const y = state.calMonth.getFullYear(), m = state.calMonth.getMonth();
      const titleEl = document.getElementById(ctx + '-cal-title');
      if (titleEl) titleEl.textContent = MONTHS_MS[m] + ' ' + y;
      const selected = ctx === 'admin'
        ? ((document.getElementById('adm-filter-date') || {}).value || todayISO)
        : (state.selectedCalDate || todayISO);
      const first = new Date(y, m, 1);
      const start = new Date(y, m, 1 - ((first.getDay() + 6) % 7));
      let cells = '';
      DAYS_MS_MON.forEach(dn => { cells += '<div class="cal-head">' + dn + '</div>'; });
      for (let i = 0; i < 42; i++) {
        const d = new Date(start.getFullYear(), start.getMonth(), start.getDate() + i);
        const ds = isoOfDate(d);
        let dot = '';
        if (ctx === 'staff') {
          const rec = state.attendance.find(a => a.staffId === state.activeStaffId && a.date === ds);
          if (rec) dot = '<span><span class="cal-dot' + calDotClassFor(rec.status) + '"></span></span>';
        } else if (state.attendance.some(a => a.date === ds)) {
          dot = '<span><span class="cal-dot info"></span></span>';
        }
        const cls = 'cal-cell' + (d.getMonth() !== m ? ' out' : '') + (ds === todayISO ? ' today' : '') + (ds === selected ? ' sel' : '');
        cells += '<button type="button" class="' + cls + '" onclick="takwimPick(\'' + ds + '\',\'' + ctx + '\')" aria-label="' + ds + '"><span class="cal-num">' + d.getDate() + '</span>' + dot + '</button>';
      }
      grid.innerHTML = cells;
      if (ctx === 'staff') {
        const el = document.getElementById('staff-cal-detail');
        if (el) {
          const rec = state.attendance.find(a => a.staffId === state.activeStaffId && a.date === selected);
          el.textContent = formatDateLong(selected) + ' — ' + (rec
            ? ('Masuk ' + formatTime12(rec.checkIn) + ' • Keluar ' + formatTime12(rec.checkOut) + ' • ' + rec.status + (rec.remark ? ' • ' + rec.remark : ''))
            : 'Tiada rekod kehadiran pada tarikh ini.');
        }
      } else {
        const el = document.getElementById('admin-cal-note');
        if (el) {
          const n = state.attendance.filter(a => a.date === selected).length;
          el.textContent = 'Tarikh laporan: ' + formatDateLong(selected) + ' (' + selected + ') • ' + n + ' rekod tempatan. Klik mana-mana tarikh untuk tukar laporan monitor.';
        }
      }
    }

    function takwimNav(delta, ctx) {
      const now = new Date();
      const base = state.calMonth || new Date(now.getFullYear(), now.getMonth(), 1);
      state.calMonth = new Date(base.getFullYear(), base.getMonth() + delta, 1);
      renderAllTakwim();
    }

    function takwimToday(ctx) {
      const now = new Date();
      state.calMonth = new Date(now.getFullYear(), now.getMonth(), 1);
      state.selectedCalDate = isoOfDate(now);
      if (ctx === 'admin') {
        const el = document.getElementById('adm-filter-date');
        if (el) el.value = state.selectedCalDate;
        renderAdminMonitor();
      } else {
        const ld = document.getElementById('leave-date');
        if (ld) ld.value = state.selectedCalDate;
      }
      renderAllTakwim();
    }

    function takwimPick(ds, ctx) {
      state.selectedCalDate = ds;
      const d = new Date(ds + 'T00:00:00');
      state.calMonth = new Date(d.getFullYear(), d.getMonth(), 1);
      if (ctx === 'admin') {
        const el = document.getElementById('adm-filter-date');
        if (el) el.value = ds;
        renderAdminMonitor();
      } else {
        const ld = document.getElementById('leave-date');
        if (ld) ld.value = ds;
      }
      renderAllTakwim();
    }

'''
    html = rep(html, "    // --- INFRASTRUCTURE CONFIG MODAL ---",
               takwim_js + "\n    // --- INFRASTRUCTURE CONFIG MODAL ---", "takwim-js")
    # 12f init + masuk workspace render takwim
    html = rep(html, "      renderCodeGsSource();", "      renderCodeGsSource();\n      renderAllTakwim();", "takwim-init")
    html = rep(html, "      if (ws === 'staff') {\n        populateStaffSelector();\n        renderStaffView();",
               "      if (ws === 'staff') {\n        populateStaffSelector();\n        renderStaffView();\n        renderTakwim('staff');", "takwim-staff-enter")
    html = rep(html, "      } else if (ws === 'admin') {\n        renderAdminMonitor();",
               "      } else if (ws === 'admin') {\n        renderTakwim('admin');\n        renderAdminMonitor();", "takwim-admin-enter")
    # 12g jam masa nyata 12-jam + tarikh penuh BM
    html = rep(html,
               "        if (c) c.textContent = now.toTimeString().split(' ')[0];\n"
               "        if (d) d.textContent = now.toLocaleDateString('ms-MY', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }).toUpperCase();",
               "        if (c) c.textContent = formatClock12(now);\n"
               "        if (d) d.textContent = formatDateLong(now).toUpperCase();",
               "clock-12h")
    # 12h polisi & rekod dipaparkan 12-jam AM/PM
    html = rep(html, "      document.getElementById('staff-pol-in').textContent = pol.in;",
               "      document.getElementById('staff-pol-in').textContent = formatTime12(pol.in);", "pol-in-12h")
    html = rep(html, "      document.getElementById('staff-pol-out').textContent = pol.out;",
               "      document.getElementById('staff-pol-out').textContent = formatTime12(pol.out);", "pol-out-12h")
    html = rep(html, "        badge.textContent = `${todayRec.status} (${todayRec.checkIn || '-'})`;",
               "        badge.textContent = `${todayRec.status} (${formatTime12(todayRec.checkIn)})`;", "badge-12h")
    html = rep(html, "          <td class=\"mono\"><strong>${esc(r.checkIn || '-')}</strong></td>",
               "          <td class=\"mono\"><strong>${esc(formatTime12(r.checkIn))}</strong></td>", "staff-in-12h")
    html = rep(html, "          <td class=\"mono\"><strong>${esc(r.checkOut || '-')}</strong></td>",
               "          <td class=\"mono\"><strong>${esc(formatTime12(r.checkOut))}</strong></td>", "staff-out-12h")
    html = rep(html, "          <td class=\"mono\">${esc(u.rec?.checkIn || '-')}</td>",
               "          <td class=\"mono\">${esc(formatTime12(u.rec?.checkIn))}</td>", "admin-in-12h")
    html = rep(html, "          <td class=\"mono\">${esc(u.rec?.checkOut || '-')}</td>",
               "          <td class=\"mono\">${esc(formatTime12(u.rec?.checkOut))}</td>", "admin-out-12h")
    html = rep(html, "      toast(`Daftar masuk direkodkan: ${nowTime} (${status})`);",
               "      toast(`Daftar masuk direkodkan: ${formatTime12(nowTime)} (${status})`);", "toast-in-12h")
    html = rep(html, "      toast(`Daftar keluar direkodkan: ${nowTime}`);",
               "      toast(`Daftar keluar direkodkan: ${formatTime12(nowTime)}`);", "toast-out-12h")
    html = rep(html, "${new Date(l.timestamp).toLocaleTimeString('en-GB')}",
               "${formatClock12(new Date(l.timestamp))}", "telemetry-12h")
    # 12i ringkasan polisi CMS 12-jam + tarikh pengumuman BM penuh
    html = rep(html,
               "      document.getElementById('staff-cms-date').textContent = `KEMASKINI: ${state.cms.announcementDate}`;\n    }",
               "      document.getElementById('staff-cms-date').textContent = `KEMASKINI: ${state.cms.announcementDate}`;\n"
               "      const polSum = document.getElementById('cms-pol-summary');\n"
               "      if (polSum) polSum.textContent = 'POLISI SEMASA — PG: ' + formatTime12(state.cms.officialTimeIn) + ' – ' + formatTime12(state.cms.officialTimeOut) + ' • PTG: ' + formatTime12(state.cms.officialTimeInPTG || '12:30') + ' – ' + formatTime12(state.cms.officialTimeOutPTG || '18:30');\n"
               "    }",
               "cms-pol-summary-js")
    html = rep(html, "      state.cms.announcementDate = new Date().toLocaleString('en-GB');",
               "      state.cms.announcementDate = formatDateLong(new Date()) + ', ' + formatClock12(new Date());", "ann-date-bm")
    html = rep(html, "        polisiPG: state.cms.officialTimeIn + ' - ' + state.cms.officialTimeOut,",
               "        polisiPG: formatTime12(state.cms.officialTimeIn) + ' - ' + formatTime12(state.cms.officialTimeOut),", "diag-pol-pg-12h")
    html = rep(html, "        polisiPTG: (state.cms.officialTimeInPTG || '12:30') + ' - ' + (state.cms.officialTimeOutPTG || '18:30'),",
               "        polisiPTG: formatTime12(state.cms.officialTimeInPTG || '12:30') + ' - ' + formatTime12(state.cms.officialTimeOutPTG || '18:30'),", "diag-pol-ptg-12h")
    # 12j monitor admin selaraskan takwim setiap kali dirender
    html = rep(html,
               "        if (meta) meta.textContent = 'TARIKH: ' + date + ' · SUMBER: ' + (state.gasUrl && state.idToken ? 'GAS + TEMPATAN' : 'TEMPATAN');\n      }\n    }\n\n    function openOverrideModal",
               "        if (meta) meta.textContent = 'TARIKH: ' + date + ' · SUMBER: ' + (state.gasUrl && state.idToken ? 'GAS + TEMPATAN' : 'TEMPATAN');\n      }\n      renderTakwim('admin');\n    }\n\n    function openOverrideModal",
               "admin-monitor-takwim-sync")

    # ---------- 13. Dev Console: General Dashboard + Section AKP/Pentadbir + Section Staff/Guru ----------
    dev_sections_html = '''
      <!-- GENERAL DASHBOARD: indikator kesihatan semua fungsi (dijana ikut keadaan sebenar) -->
      <div class="box" style="border-left:4px solid var(--ok);">
        <div class="box-head">
          <strong class="mono">GENERAL DASHBOARD — STATUS SISTEM</strong>
          <span class="bdg ok" id="sys-overview-badge">MENYEMAK…</span>
        </div>
        <div class="mono mut" id="sys-lastcheck" style="font-size:11px;">Indikator dijana automatik mengikut fungsi sebenar sistem.</div>
        <div class="sys-grid" id="sys-indicators"></div>
        <div class="sys-legend">
          <span><span class="sys-dot ok"></span>HIJAU = OK / BERFUNGSI</span>
          <span><span class="sys-dot warn"></span>OREN = AMARAN / PERLU PERHATIAN</span>
          <span><span class="sys-dot err"></span>MERAH = ERROR / RALAT</span>
          <span><span class="sys-dot idle"></span>HITAM = IDLE / TIDAK DIKONFIGURASI</span>
        </div>
      </div>

      <!-- SECTION KHAS: AKP / PENTADBIR -->
      <div class="box" style="border-left:4px solid var(--warn);">
        <div class="box-head">
          <strong class="mono">SECTION KHAS — AKP / PENTADBIR</strong>
          <span class="bdg warn">MONITOR ADMIN</span>
        </div>
        <p class="mut" style="font-size:12px;margin-bottom:6px;">Fungsi portal pentadbir: Pemantauan Harian &amp; Eksport CSV, Direktori Gmail 130 warga, CMS Portal Sekolah, dan Lapor Insiden ke Dev. Status dijana daripada data semasa.</p>
        <div class="sys-grid" id="dev-admin-dash"></div>
      </div>

      <!-- SECTION KHAS: STAFF / GURU -->
      <div class="box" style="border-left:4px solid var(--info);">
        <div class="box-head">
          <strong class="mono">SECTION KHAS — STAFF / GURU</strong>
          <span class="bdg info">MONITOR PORTAL GURU</span>
        </div>
        <p class="mut" style="font-size:12px;margin-bottom:6px;">Fungsi portal staff/guru: Terminal Masa Nyata, Daftar Masuk/Keluar, Status Khas (CRK/MC/Kursus/Urusan Rasmi), Log Peribadi, Buletin CMS, Takwim dan QR.</p>
        <div class="sys-grid" id="dev-staff-dash"></div>
      </div>

'''
    html = rep(html, "      <!-- Sub-Navigasi Dev Full-Suite -->",
               dev_sections_html + "      <!-- Sub-Navigasi Dev Full-Suite -->", "dev-sections-html")

    dev_dash_js = r'''
    function sysLevelMeta(level) {
      if (level === 'ok') return ['OK', 'ok'];
      if (level === 'warn') return ['AMARAN', 'warn'];
      if (level === 'err') return ['ERROR', 'err'];
      return ['IDLE', 'idle'];
    }
    function sysCard(name, level, metric, detail, action) {
      const meta = sysLevelMeta(level);
      let h = '<div class="sys-card"><div class="sys-name"><span class="sys-dot ' + meta[1] + '"></span>' + esc(name) + '</div>';
      h += '<div class="sys-status st-' + meta[1] + '">' + meta[0] + '</div>';
      if (metric) h += '<div class="sys-metric">' + esc(metric) + '</div>';
      if (detail) h += '<div class="sys-detail">' + esc(detail) + '</div>';
      if (action) h += '<button type="button" onclick="' + action + '">BUKA FUNGSI →</button>';
      return h + '</div>';
    }

    function renderSystemDashboard() {
      const grid = document.getElementById('sys-indicators');
      if (!grid) return;
      const checks = [];

      // Frontend & data induk
      if (state.users.length === 130) checks.push(['Aplikasi Frontend', 'ok', '130 warga G001–G116 + A001–A014 dimuatkan']);
      else if (state.users.length > 0) checks.push(['Aplikasi Frontend', 'warn', state.users.length + ' warga dimuatkan — bukan 130']);
      else checks.push(['Aplikasi Frontend', 'err', 'Tiada data warga dimuatkan']);

      // Jam masa nyata
      const clockEl = document.getElementById('live-clock');
      const clockTxt = clockEl ? clockEl.textContent.trim() : '';
      if (/(AM|PM)$/.test(clockTxt)) checks.push(['Jam Masa Nyata 12-jam', 'ok', clockTxt + ' • ' + formatDateLong(new Date())]);
      else checks.push(['Jam Masa Nyata 12-jam', 'err', 'Jam masa nyata tidak berformat AM/PM']);

      // Google Apps Script backend
      if (state.gasUrl && state.idToken) checks.push(['Backend GAS / Sheets', 'ok', 'Terhubung — sync aktif apabila log masuk Gmail']);
      else if (state.gasUrl) checks.push(['Backend GAS / Sheets', 'warn', 'URL GAS dikonfigurasi — belum log masuk, sync ditangguhkan']);
      else checks.push(['Backend GAS / Sheets', 'idle', 'Mod tempatan — URL GAS belum dikonfigurasi di [⚙ KONFIG GAS/OAUTH]']);

      // Google OAuth
      if (state.clientId && state.gasUrl) checks.push(['Google OAuth 2.0', 'ok', 'Client ID dikonfigurasi']);
      else if (state.clientId || state.gasUrl) checks.push(['Google OAuth 2.0', 'warn', 'Konfigurasi OAuth/GAS tidak lengkap']);
      else checks.push(['Google OAuth 2.0', 'idle', 'Belum dikonfigurasi — portal tempatan digunakan']);

      // Storan tempatan
      let storageLevel = 'ok', storageDetail = 'Boleh ditulis';
      try {
        localStorage.setItem('ehadir_probe', '1');
        localStorage.removeItem('ehadir_probe');
        const bytes = Object.keys(KEYS).reduce((s, k) => s + ((localStorage.getItem(KEYS[k]) || '').length), 0);
        storageDetail = 'localStorage sihat • data tempatan ≈' + Math.round(bytes / 1024) + ' KB';
      } catch (e) { storageLevel = 'err'; storageDetail = 'localStorage tidak boleh ditulis: ' + e.message; }
      checks.push(['Storan Tempatan', storageLevel, storageDetail]);

      // PWA / Service Worker
      if (state.swStatus === 'BERDAFTAR') checks.push(['PWA / Service Worker', 'ok', 'Service Worker berdaftar — boleh pasang sebagai app']);
      else if (state.swStatus.indexOf('N/A') === 0) checks.push(['PWA / Service Worker', 'warn', 'Perlukan HTTP(S) — buka melalui start.bat/server.py, bukan file://']);
      else if (state.swStatus.indexOf('GAGAL') === 0) checks.push(['PWA / Service Worker', 'err', 'Pendaftaran Service Worker gagal']);
      else if (state.swStatus === 'TIDAK DISOKONG') checks.push(['PWA / Service Worker', 'warn', 'Pelayar ini tidak menyokong Service Worker']);
      else checks.push(['PWA / Service Worker', 'idle', 'Status: ' + state.swStatus]);

      // CMS sekolah
      if (state.cms.schoolName && state.cms.schoolCode) {
        checks.push(['CMS Sekolah', 'ok', state.cms.schoolCode + ' • PG ' + formatTime12(state.cms.officialTimeIn) + '–' + formatTime12(state.cms.officialTimeOut) + ' • PTG ' + formatTime12(state.cms.officialTimeInPTG || '12:30') + '–' + formatTime12(state.cms.officialTimeOutPTG || '18:30')]);
      } else checks.push(['CMS Sekolah', 'err', 'Identiti sekolah tidak lengkap dalam CMS']);

      // Rekod kehadiran & sync
      const pending = state.attendance.filter(a => a.synced === false).length;
      if (pending > 0) checks.push(['Penyegerakan Rekod', 'warn', pending + ' rekod belum sync ke GAS (tersimpan tempatan)']);
      else if (state.attendance.length > 0) checks.push(['Penyegerakan Rekod', 'ok', state.attendance.length + ' rekod kehadiran tempatan']);
      else checks.push(['Penyegerakan Rekod', 'idle', 'Belum ada rekod kehadiran — portal sedia digunakan']);

      // Telemetri
      const tErr = state.telemetry.filter(l => l.outcome === 'ERROR').length;
      const tDenied = state.telemetry.filter(l => l.outcome === 'DENIED').length;
      if (tErr > 0) checks.push(['Telemetri & Audit', 'warn', tErr + ' error direkod — semak Telemetry Stream di bawah']);
      else if (tDenied > 0) checks.push(['Telemetri & Audit', 'warn', tDenied + ' cubaan akses luar disekat (DENIED)']);
      else if (state.telemetry.length > 0) checks.push(['Telemetri & Audit', 'ok', state.telemetry.length + ' peristiwa direkod, tiada error']);
      else checks.push(['Telemetri & Audit', 'idle', 'Belum ada peristiwa telemetri']);

      // Takwim
      const calCells = document.querySelectorAll('#staff-cal-grid .cal-cell').length;
      if (calCells === 42) checks.push(['Takwim & Kalendar', 'ok', 'Kalendar ' + MONTHS_MS[new Date().getMonth()] + ' ' + new Date().getFullYear() + ' dirender (42 sel)']);
      else checks.push(['Takwim & Kalendar', 'warn', 'Grid takwim belum lengkap (' + calCells + '/42 sel)']);

      grid.innerHTML = checks.map(c => sysCard(c[0], c[1], '', c[2])).join('');

      const nOk = checks.filter(c => c[1] === 'ok').length;
      const nWarn = checks.filter(c => c[1] === 'warn').length;
      const nErr = checks.filter(c => c[1] === 'err').length;
      const nIdle = checks.filter(c => c[1] === 'idle').length;
      const badge = document.getElementById('sys-overview-badge');
      if (badge) {
        if (nErr > 0) { badge.textContent = '🔴 ADA RALAT — SEMAK DI BAWAH'; badge.className = 'bdg err'; }
        else if (nWarn > 0) { badge.textContent = '🟠 PERLU PERHATIAN'; badge.className = 'bdg warn'; }
        else { badge.textContent = '🟢 SISTEM BERFUNGSI' + (state.gasUrl ? '' : ' (MOD TEMPATAN)'); badge.className = 'bdg ok'; }
      }
      const last = document.getElementById('sys-lastcheck');
      if (last) last.textContent = 'Semakan terakhir: ' + formatDateLong(new Date()) + ', ' + formatClock12(new Date()) + ' • OK ' + nOk + ' • AMARAN ' + nWarn + ' • ERROR ' + nErr + ' • IDLE ' + nIdle;
      return checks;
    }

    function devJump(ws, tab) {
      enterWorkspace(ws);
      if (ws === 'admin' && tab) switchAdminTab(tab);
    }

    function renderDevRoleDashboards() {
      const today = getTodayISO();
      const dayRecs = state.attendance.filter(a => a.date === today);
      const byStatus = s => dayRecs.filter(a => a.status === s).length;
      const specialStatuses = ['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'];
      const nSpecialToday = dayRecs.filter(a => specialStatuses.includes(a.status)).length;

      // --- Dashboard Section AKP / Pentadbir ---
      const admEl = document.getElementById('dev-admin-dash');
      if (admEl) {
        const mapped = state.users.filter(u => (u.email || '').includes('@')).length;
        const incidents = state.telemetry.filter(l => l.category === 'ADMIN_INCIDENT').length;
        const lastExport = state.telemetry.find(l => l.eventName === 'EXPORT_ATTENDANCE_CSV');
        const cards = [
          sysCard('Pemantauan Harian', dayRecs.length ? 'ok' : 'idle', dayRecs.length + ' rekod hari ini',
            'Hadir ' + byStatus('Hadir') + ' • Lewat ' + byStatus('Lewat') + ' • Khas ' + nSpecialToday + ' • Belum ' + Math.max(0, state.users.length - dayRecs.length) + ' (' + formatDateLong(today) + ')',
            "devJump('admin','monitor')"),
          sysCard('Direktori Gmail (130)', mapped === state.users.length ? 'ok' : (mapped > 0 ? 'warn' : 'idle'), mapped + '/' + state.users.length + ' Gmail dipetakan',
            mapped === state.users.length ? 'Semua warga mempunyai Gmail berdaftar' : (state.users.length - mapped) + ' warga belum mempunyai Gmail — isi di tab Direktori',
            "devJump('admin','directory')"),
          sysCard('CMS Portal Sekolah', (state.cms.schoolName && state.cms.schoolCode) ? 'ok' : 'err', state.cms.schoolCode || '-',
            esc(state.cms.schoolName) + ' • PG ' + formatTime12(state.cms.officialTimeIn) + '–' + formatTime12(state.cms.officialTimeOut) + ' • PTG ' + formatTime12(state.cms.officialTimeInPTG || '12:30') + '–' + formatTime12(state.cms.officialTimeOutPTG || '18:30'),
            "devJump('admin','cms')"),
          sysCard('Buletin Pengumuman', state.cms.announcementTitle ? 'ok' : 'idle', state.cms.announcementTitle ? 'DITERBITKAN' : 'TIADA BULETIN',
            state.cms.announcementTitle ? (state.cms.announcementTitle + ' (' + (state.cms.announcementDate || '-') + ')') : 'Belum ada pengumuman diterbitkan ke portal guru',
            "devJump('admin','cms')"),
          sysCard('Eksport / Import CSV', lastExport ? 'ok' : 'idle', lastExport ? 'PERNAH DIEKSPORT' : 'SEDIA DIGUNAKAN',
            lastExport ? ('Terakhir: ' + formatClock12(new Date(lastExport.timestamp)) + ' — ' + lastExport.details) : 'Eksport laporan & import pukal Gmail belum digunakan sesi ini',
            "devJump('admin','monitor')"),
          sysCard('Lapor Insiden ke Dev', incidents > 0 ? 'warn' : 'ok', incidents + ' tiket insiden',
            incidents > 0 ? 'Ada tiket insiden direkod — semak Telemetry Stream' : 'Tiada insiden direkodkan pentadbir',
            "devJump('admin','incident')")
        ];
        admEl.innerHTML = cards.join('');
      }

      // --- Dashboard Section Staff / Guru ---
      const staffEl = document.getElementById('dev-staff-dash');
      if (staffEl) {
        const active = state.users.find(u => u.id === state.activeStaffId) || state.users[0];
        const pol = active ? sessionPolicy(active) : null;
        const nIn = dayRecs.filter(a => a.checkIn).length;
        const nOut = dayRecs.filter(a => a.checkOut).length;
        const nSpecialAll = state.attendance.filter(a => specialStatuses.includes(a.status)).length;
        const calCells = document.querySelectorAll('#staff-cal-grid .cal-cell').length;
        const cards = [
          sysCard('Terminal Masa Nyata', document.getElementById('live-clock') && /(AM|PM)$/.test(document.getElementById('live-clock').textContent.trim()) ? 'ok' : 'err',
            formatClock12(new Date()), formatDateLong(new Date()) + ' • Polisi aktif: ' + (pol ? formatTime12(pol.in) + ' – ' + formatTime12(pol.out) : '-'),
            "devJump('staff','')"),
          sysCard('Daftar Masuk / Keluar', dayRecs.length ? 'ok' : 'idle', nIn + ' masuk • ' + nOut + ' keluar',
            'Rekod hari ini (' + today + '): Hadir ' + byStatus('Hadir') + ' • Lewat ' + byStatus('Lewat'),
            "devJump('staff','')"),
          sysCard('Status Khas Guru', (nSpecialToday || nSpecialAll) ? 'ok' : 'idle', nSpecialAll + ' rekod khas',
            'Hari ini ' + nSpecialToday + ' (Urusan Rasmi / Kursus / CRK / MC) daripada jumlah keseluruhan',
            "devJump('staff','')"),
          sysCard('Log Peribadi Aktif', active ? 'ok' : 'err', active ? active.id : '-',
            active ? (active.name + ' • Sesi ' + (active.ppki ? 'PPKI (PG)' : active.session)) : 'Tiada staff aktif dipilih',
            "devJump('staff','')"),
          sysCard('Buletin di Portal Guru', state.cms.announcementTitle ? 'ok' : 'idle', state.cms.announcementTitle ? 'DIPAPARKAN' : 'TIADA',
            state.cms.announcementTitle ? state.cms.announcementTitle : 'Portal guru belum menerima pengumuman CMS',
            "devJump('staff','')"),
          sysCard('Takwim & QR Portal Guru', calCells === 42 ? 'ok' : 'warn', state.selectedCalDate || today,
            formatDateLong(state.selectedCalDate || today) + ' • Takwim ' + MONTHS_MS[new Date().getMonth()] + ' ' + new Date().getFullYear() + ' • Token QR: ' + (state.cms.qrToken || '-'),
            "devJump('staff','')")
        ];
        staffEl.innerHTML = cards.join('');
      }
    }

'''
    html = rep(html, "    // --- INFRASTRUCTURE CONFIG MODAL ---",
               dev_dash_js + "\n    // --- INFRASTRUCTURE CONFIG MODAL ---", "dev-dashboard-js")
    # Panggil dashboard sebaik masuk Dev + setiap telemetri baharu + semakan berkala 5 saat
    html = rep(html,
               "      } else if (ws === 'dev') {\n        renderDevTelemetry();\n        renderDiagnostics();\n        startDevPolling();\n      }",
               "      } else if (ws === 'dev') {\n        renderSystemDashboard();\n        renderDevRoleDashboards();\n        renderDevTelemetry();\n        renderDiagnostics();\n        startDevPolling();\n      }",
               "dev-enter-dashboards")
    html = rep(html, "      state.telemetry.unshift(entry);\n      saveLocalStore();\n      if (state.workspace === 'dev') renderDevTelemetry();",
               "      state.telemetry.unshift(entry);\n      saveLocalStore();\n      if (state.workspace === 'dev') { renderDevTelemetry(); renderSystemDashboard(); renderDevRoleDashboards(); }",
               "dev-telemetry-dashboards")
    html = rep(html, "      renderCodeGsSource();\n      renderAllTakwim();",
               "      renderCodeGsSource();\n      renderAllTakwim();\n      setInterval(() => { if (state.workspace === 'dev') { renderSystemDashboard(); renderDevRoleDashboards(); } }, 5000);",
               "dev-dashboard-interval")

    # ---------- 14. Susulan Tidak Hadir (Bersebab/Tidak Bersebab) + Laporan Staff ke Dev ----------
    html = rep(html, '          <div><span>BELUM DIREKOD</span><b id="adm-kpi-absent" class="acc">130</b></div>',
               '          <div><span>BELUM HADIR / TIDAK HADIR</span><b id="adm-kpi-absent" class="acc">130</b></div>', "kpi-absent-label")
    html = rep(html, '                  <option value="Belum Direkod">Belum Direkod</option>',
               '                  <option value="Belum Direkod">Belum Direkod</option>\n'
               '                  <option value="Cuti Bersebab">Tidak Hadir (Cuti Bersebab)</option>\n'
               '                  <option value="Tidak Hadir (Tidak Bersebab)">Tidak Hadir (Tidak Bersebab)</option>',
               "adm-status-filter-absent")
    html = rep(html,
               '          <select id="ovr-status">\n'
               '            <option value="Hadir">Hadir</option>\n'
               '            <option value="Lewat">Lewat</option>\n'
               '            <option value="Urusan Rasmi">Urusan Rasmi</option>\n'
               '            <option value="Kursus / Bengkel">Kursus / Bengkel</option>\n'
               '            <option value="CRK">CRK</option>\n'
               '            <option value="Cuti Sakit (MC)">Cuti Sakit (MC)</option>\n'
               '          </select>',
               '          <select id="ovr-status">\n'
               '            <option value="Hadir">Hadir</option>\n'
               '            <option value="Lewat">Lewat</option>\n'
               '            <option value="Urusan Rasmi">Urusan Rasmi</option>\n'
               '            <option value="Kursus / Bengkel">Kursus / Bengkel</option>\n'
               '            <option value="CRK">CRK</option>\n'
               '            <option value="Cuti Sakit (MC)">Cuti Sakit (MC)</option>\n'
               '            <option value="Cuti Bersebab">Tidak Hadir — Cuti Bersebab (diluluskan/kecemasan)</option>\n'
               '            <option value="Tidak Hadir (Tidak Bersebab)">Tidak Hadir (Tidak Bersebab)</option>\n'
               '          </select>',
               "override-absent-statuses")
    html = rep(html,
               "        else if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'].includes(status)) official++;",
               "        else if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab'].includes(status)) official++;",
               "kpi-official-bersebab")
    html = rep(html,
               "          (stFilter === 'SPECIAL' && ['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'].includes(item.status)) ||",
               "          (stFilter === 'SPECIAL' && ['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab'].includes(item.status)) ||",
               "filter-special-bersebab")
    html = rep(html, "      const specialStatuses = ['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'];",
               "      const specialStatuses = ['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab'];",
               "dev-dash-special-bersebab")
    html = rep(html,
               "      const cls = st === 'Hadir' ? 'ok' : st === 'Lewat' ? 'warn' : st === 'Belum Direkod' ? 'err' : 'info';",
               "      const cls = st === 'Hadir' ? 'ok' : st === 'Lewat' ? 'warn' : (st === 'Belum Direkod' || st === 'Tidak Hadir (Tidak Bersebab)') ? 'err' : 'info';",
               "badge-absent-err")
    html = rep(html,
               "      if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)'].includes(status)) return ' info';",
               "      if (status === 'Tidak Hadir (Tidak Bersebab)') return ' err';\n"
               "      if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab'].includes(status)) return ' info';",
               "takwim-dot-absent")
    # Borang laporan staff terus ke Dev (di portal guru, bawah Takwim)
    staff_report_box = (
        '\n      <div class="box">\n'
        '        <div class="box-head"><strong class="mono">LAPOR MASALAH KE DEV</strong><span class="bdg warn">TEKNikal</span></div>\n'
        '        <form id="staff-incident-form" onsubmit="submitStaffIncident(event)">\n'
        '          <div class="fld"><label>Kategori Masalah</label>\n'
        '            <select id="rep-cat">\n'
        '              <option value="CHECKIN_PROBLEM">Masalah Daftar Masuk / Keluar</option>\n'
        '              <option value="AUTH_GMAIL">Masalah Log Masuk Gmail / Token</option>\n'
        '              <option value="SYNC_LATENCY">Rekod Tidak Muncul Pada Admin (Sync)</option>\n'
        '              <option value="DATA_CORRECTION">Rekod Kehadiran Salah — Minta Audit</option>\n'
        '              <option value="SYSTEM_ENHANCEMENT">Cadangan Penambahbaikan</option>\n'
        '            </select></div>\n'
        '          <div class="fld"><label>Huraian (nyatakan masa, skrin &amp; tindakan yang dilakukan) *</label>\n'
        '            <textarea id="rep-detail" rows="3" required placeholder="Contoh: 07:42 AM klik Daftar Masuk, mesej ralat…"></textarea></div>\n'
        '          <button type="submit" class="primary" style="width:100%;">HANTAR LAPORAN KE DEV</button>\n'
        '        </form>\n'
        '        <p class="mut" style="font-size:11px;margin-top:8px;">Dalam mod GAS, laporan masuk terus ke TelemetryLogs untuk Dev. Dalam mod tempatan, laporan tersimpan pada peranti ini — tunjukkan skrin ini kepada AKP/Dev.</p>\n'
        '      </div>')
    html = rep(html, "Garisan tebal = hari ini</span></div>\n      </div>\n    </main>",
               "Garisan tebal = hari ini</span></div>\n      </div>" + staff_report_box + "\n    </main>",
               "staff-report-box")
    staff_incident_js = r'''
    function submitStaffIncident(e) {
      e.preventDefault();
      const cat = document.getElementById('rep-cat').value;
      const detail = document.getElementById('rep-detail').value.trim();
      const u = state.users.find(x => x.id === state.activeStaffId);
      logTelemetry('STAFF_INCIDENT', cat, 'ERROR', '[' + (u ? u.id : '?') + '] ' + detail);
      e.target.reset();
      toast('Laporan dihantar ke konsol Dev. Sila catat masa laporan untuk rujukan AKP/Dev.');
    }

'''
    html = rep(html, "    function submitAdminIncident(e) {", staff_incident_js + "    function submitAdminIncident(e) {", "staff-incident-js")

    # ---------- 16. Laporan Penuh Pentadbir/AKP: Excel (.xlsx) + Cetak/PDF, ikut Minggu/Bulan/Individu ----------
    html = rep(html,
               '        <button type="button" id="admtab-incident" onclick="switchAdminTab(\'incident\')">04. LAPOR INSIDEN KE DEV</button>',
               '        <button type="button" id="admtab-incident" onclick="switchAdminTab(\'incident\')">04. LAPOR INSIDEN KE DEV</button>\n'
               '        <button type="button" id="admtab-report" onclick="switchAdminTab(\'report\')">05. LAPORAN PENUH (EXCEL/PDF)</button>',
               "adm-tab-report")
    html = rep(html,
               '<button type="button" class="primary" onclick="exportCSV()">[&darr; EKSPORT CSV]</button>',
               '<button type="button" onclick="switchAdminTab(\'report\')">LAPORAN PENUH →</button>\n'
               '            <button type="button" class="primary" onclick="exportCSV()">[&darr; EKSPORT CSV]</button>',
               "adm-monitor-report-shortcut")
    report_panel_html = '''
      <!-- MODUL ADMIN 05: LAPORAN PENUH (EXCEL / PDF) -->
      <section id="admpanel-report" class="hidden">
        <div class="box">
          <div class="box-head">
            <strong class="mono">LAPORAN PENUH — MUAT TURUN EXCEL (.xlsx) / CETAK PDF</strong>
            <span class="bdg ok">MINGGU · BULAN · INDIVIDU</span>
          </div>
          <p class="mut" style="font-size:12px;margin-bottom:12px;">Pilih tempoh <b>mengikut Minggu (dengan nombor minggu ISO)</b>, <b>bulan (nama bulan, 1 hingga akhir bulan)</b> atau julat tarikh; kemudian pilih skop <b>semua warga</b> atau <b>seorang individu</b>. Excel mengandungi 3 sheet: Ringkasan, Rekod Harian dan Matriks. PDF dihasilkan melalui dialog cetak — pilih “Save as PDF” (susunan A4 landscape).</p>
          <div class="rep-controls">
            <div class="fld" style="margin:0;">
              <label>Mod Tempoh</label>
              <select id="rep-mode" onchange="onReportParams()">
                <option value="minggu">Ikut Minggu (nombor minggu)</option>
                <option value="bulan" selected>Ikut Bulan (nama bulan)</option>
                <option value="range">Julat Tarikh Sendiri</option>
              </select>
            </div>
            <div class="fld hidden" style="margin:0;" id="rep-week-wrap">
              <label>Minggu (ISO)</label>
              <input type="week" id="rep-week" onchange="onReportParams()" />
            </div>
            <div class="fld" style="margin:0;" id="rep-month-wrap">
              <label>Bulan &amp; Tahun</label>
              <input type="month" id="rep-month" onchange="onReportParams()" />
            </div>
            <div class="fld hidden" style="margin:0;" id="rep-range-wrap">
              <label>Dari Tarikh</label>
              <input type="date" id="rep-from" onchange="onReportParams()" />
            </div>
            <div class="fld hidden" style="margin:0;" id="rep-to-wrap">
              <label>Hingga Tarikh</label>
              <input type="date" id="rep-to" onchange="onReportParams()" />
            </div>
            <div class="fld" style="margin:0;">
              <label>Skop Laporan</label>
              <select id="rep-scope" onchange="onReportParams()">
                <option value="penuh" selected>Semua Warga (130)</option>
                <option value="individu">Seorang Individu Sahaja</option>
              </select>
            </div>
            <div class="fld hidden" style="margin:0;" id="rep-individual-wrap">
              <label>Cari ID / Nama Guru / AKP</label>
              <input type="text" id="rep-staff-search" placeholder="Taip nama atau ID…" oninput="populateReportStaffOptions(this.value)" />
            </div>
            <div class="fld hidden" style="margin:0;" id="rep-staff-wrap">
              <label>Pilih Individu</label>
              <select id="rep-staff" onchange="onReportParams()"></select>
            </div>
          </div>
          <div class="mono" id="rep-period-label" style="font-size:12px;margin-bottom:12px;"></div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
            <button type="button" class="primary" onclick="downloadReportExcel()">[↓ MUAT TURUN EXCEL (.xlsx)]</button>
            <button type="button" onclick="printReport()">[⎙ CETAK / SIMPAN PDF]</button>
          </div>
          <p class="mut" style="font-size:11px;margin-bottom:10px;" id="rep-source-note">Hari bekerja untuk kiraan “Belum Direkod” ialah Isnin–Jumaat dalam tempoh. Dalam mod GAS, laporan merangkumi data Sheets yang telah disegerakkan ke peranti ini; dalam mod tempatan, laporan meliputi data tempatan peranti sahaja.</p>
          <div class="rep-preview" id="report-preview"></div>
        </div>
      </section>
'''
    html = rep(html,
               '            <button type="submit" class="primary" style="width:100%;">HANTAR KE KONSOL DEVELOPER</button>\n'
               '          </form>\n'
               '        </div>\n'
               '      </section>\n'
               '    </main>',
               '            <button type="submit" class="primary" style="width:100%;">HANTAR KE KONSOL DEVELOPER</button>\n'
               '          </form>\n'
               '        </div>\n'
               '      </section>\n' + report_panel_html + '    </main>',
               "adm-report-panel")
    html = rep(html, "  <!-- TOAST CONTAINER -->",
               '  <div id="print-report-area"></div>\n\n  <!-- TOAST CONTAINER -->', "print-report-area")
    html = rep(html, "      ['monitor', 'directory', 'cms', 'incident'].forEach(t => {",
               "      ['monitor', 'directory', 'cms', 'incident', 'report'].forEach(t => {", "adm-tab-report-array")
    html = rep(html, "      if (tab === 'cms') { hydrateCMSForm(); renderQRPoster(); }",
               "      if (tab === 'cms') { hydrateCMSForm(); renderQRPoster(); }\n      if (tab === 'report') initReportPanel();",
               "adm-report-init-call")

    report_js = r'''
    // ---------- LAPORAN PENUH (Pentadbir/AKP) ----------
    function isoWeekInfo(d) {
      const date = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
      const dayNum = date.getUTCDay() || 7;
      date.setUTCDate(date.getUTCDate() + 4 - dayNum);
      const yearStart = new Date(Date.UTC(date.getUTCFullYear(), 0, 1));
      const week = Math.ceil((((date - yearStart) / 86400000) + 1) / 7);
      return { year: date.getUTCFullYear(), week };
    }
    function mondayOfISOWeek(year, week) {
      const jan4 = new Date(year, 0, 4);
      const mondayOfWeek1 = new Date(jan4.getFullYear(), jan4.getMonth(), jan4.getDate() - ((jan4.getDay() + 6) % 7));
      return new Date(mondayOfWeek1.getFullYear(), mondayOfWeek1.getMonth(), mondayOfWeek1.getDate() + (week - 1) * 7);
    }
    function reportRange() {
      const mode = document.getElementById('rep-mode').value;
      const today = new Date();
      if (mode === 'minggu') {
        let y = today.getFullYear(), w = isoWeekInfo(today).week;
        const v = document.getElementById('rep-week').value || '';
        const m = v.match(/^(\d{4})-W(\d{2})$/);
        if (m) { y = parseInt(m[1], 10); w = parseInt(m[2], 10); }
        const from = mondayOfISOWeek(y, w);
        const to = new Date(from.getFullYear(), from.getMonth(), from.getDate() + 6);
        return { mode, from: isoOfDate(from), to: isoOfDate(to), label: 'Minggu ' + w + ' (' + y + ') — ' + formatDateLong(from) + ' hingga ' + formatDateLong(to) };
      }
      if (mode === 'range') {
        let from = document.getElementById('rep-from').value || isoOfDate(today);
        let to = document.getElementById('rep-to').value || from;
        if (from > to) { const t = from; from = to; to = t; }
        return { mode, from, to, label: formatDateLong(from) + ' hingga ' + formatDateLong(to) };
      }
      // bulan (lalai)
      const v = document.getElementById('rep-month').value || '';
      const m = v.match(/^(\d{4})-(\d{2})$/);
      const y = m ? parseInt(m[1], 10) : today.getFullYear();
      const mo = m ? parseInt(m[2], 10) - 1 : today.getMonth();
      const fromD = new Date(y, mo, 1);
      const toD = new Date(y, mo + 1, 0);
      return { mode: 'bulan', from: isoOfDate(fromD), to: isoOfDate(toD), label: MONTHS_MS[mo] + ' ' + y + ' — ' + formatDateLong(fromD) + ' hingga ' + formatDateLong(toD) };
    }
    function reportStaffList() {
      const scope = document.getElementById('rep-scope').value;
      if (scope === 'individu') {
        const id = document.getElementById('rep-staff').value;
        const u = state.users.find(x => x.id === id);
        return u ? [u] : state.users.slice(0, 1);
      }
      return state.users;
    }
    function computeReportData() {
      const range = reportRange();
      const scope = document.getElementById('rep-scope').value;
      const allDates = [];
      for (let d = new Date(range.from + 'T00:00:00'); ; d.setDate(d.getDate() + 1)) {
        const ds = isoOfDate(d);
        allDates.push(ds);
        if (ds >= range.to) break;
      }
      const workingDates = allDates.filter(ds => {
        const day = new Date(ds + 'T00:00:00').getDay();
        return day >= 1 && day <= 5;
      });
      const keys = ['Hadir', 'Lewat', 'Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab', 'Tidak Hadir (Tidak Bersebab)'];
      const rows = reportStaffList().map(u => {
        const recs = state.attendance.filter(a => a.staffId === u.id && a.date >= range.from && a.date <= range.to)
          .sort((a, b) => a.date.localeCompare(b.date));
        const byDate = {};
        recs.forEach(r => { if (!byDate[r.date]) byDate[r.date] = r; });
        const counts = {};
        keys.forEach(k => { counts[k] = recs.filter(r => r.status === k).length; });
        const workedDays = new Set(recs.map(r => r.date).filter(ds => workingDates.includes(ds))).size;
        counts['Belum Direkod'] = Math.max(0, workingDates.length - workedDays);
        return { u, counts, byDate, recs };
      });
      const daily = [];
      rows.forEach(r => r.recs.forEach(rec => daily.push({ date: rec.date, u: r.u, rec })));
      daily.sort((a, b) => a.date.localeCompare(b.date) || a.u.id.localeCompare(b.u.id));
      return { ...range, scope, allDates, workingDates, rows, daily };
    }
    function reportStatusCode(status) {
      const map = { 'Hadir': 'H', 'Lewat': 'Lw', 'Urusan Rasmi': 'UR', 'Kursus / Bengkel': 'KB', 'CRK': 'CRK', 'Cuti Sakit (MC)': 'MC', 'Cuti Bersebab': 'CB', 'Tidak Hadir (Tidak Bersebab)': 'TB' };
      return map[status] || '•';
    }
    function reportStatusClass(status, ds) {
      if (status === 'Hadir') return 'rc-hadir';
      if (status === 'Lewat') return 'rc-lewat';
      if (status === 'Tidak Hadir (Tidak Bersebab)') return 'rc-tiada';
      if (['Urusan Rasmi', 'Kursus / Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab'].includes(status)) return 'rc-khas';
      const day = new Date(ds + 'T00:00:00').getDay();
      return (day === 0 || day === 6) ? 'rc-weekend' : '';
    }
    function renderReportSheetHTML(data) {
      const scopeLabel = data.scope === 'individu' && data.rows[0] ? ('Individu: ' + data.rows[0].u.id + ' — ' + data.rows[0].u.name) : 'Semua warga (' + data.rows.length + ' orang)';
      const headers = ['ID', 'Nama', 'Jawatan', 'Kat/Sesi', 'Hadir', 'Lewat', 'Urusan', 'Kursus', 'CRK', 'MC', 'Cuti Bersebab', 'Tidak Bersebab', 'Belum', 'Hari Direkod'];
      const headRow = headers.map(h => `<th>${esc(h)}</th>`).join('');
      const bodyRows = data.rows.map(r => {
        const c = r.counts;
        return '<tr><td class="mono"><strong>' + esc(r.u.id) + '</strong></td><td>' + esc(r.u.name) + '</td><td>' + esc(r.u.position) +
          '</td><td class="mono">' + esc(r.u.category) + ' • ' + esc(r.u.session) + (r.u.ppki ? ' • PPKI' : '') +
          '</td><td>' + c['Hadir'] + '</td><td>' + c['Lewat'] + '</td><td>' + c['Urusan Rasmi'] + '</td><td>' + c['Kursus / Bengkel'] +
          '</td><td>' + c['CRK'] + '</td><td>' + c['Cuti Sakit (MC)'] + '</td><td>' + c['Cuti Bersebab'] + '</td><td>' + c['Tidak Hadir (Tidak Bersebab)'] +
          '</td><td><strong>' + c['Belum Direkod'] + '</strong></td><td>' + Object.keys(r.byDate).length + '</td></tr>';
      }).join('');
      const dateHeads = data.allDates.map(ds => {
        const d = new Date(ds + 'T00:00:00');
        const wk = (d.getDay() === 0 || d.getDay() === 6) ? ' class="rc-weekend"' : '';
        return '<th' + wk + '>' + d.getDate() + '<br><span style="font-weight:400;font-size:9px">' + DAYS_MS_MON[(d.getDay() + 6) % 7].slice(0, 2).toUpperCase() + '</span></th>';
      }).join('');
      const matrixRows = data.rows.map(r =>
        '<tr><td class="mono lft"><strong>' + esc(r.u.id) + '</strong></td><td class="lft">' + esc(r.u.name) + '</td>' +
        data.allDates.map(ds => {
          const rec = r.byDate[ds];
          const cls = reportStatusClass(rec ? rec.status : '', ds);
          return '<td class="' + cls + '">' + (rec ? reportStatusCode(rec.status) : '–') + '</td>';
        }).join('') + '</tr>').join('');
      let detail = '';
      if (data.scope === 'individu' && data.rows[0]) {
        const recs = data.rows[0].recs;
        detail = '<h3>Rekod Harian — ' + esc(data.rows[0].u.name) + '</h3><table><tr><th>Tarikh</th><th>Hari</th><th>Masuk</th><th>Keluar</th><th>Status</th><th>Catatan</th></tr>' +
          (recs.length ? recs.map(rec =>
            '<tr><td class="mono">' + esc(rec.date) + '</td><td>' + esc(formatDateLong(rec.date).split(',')[0]) + '</td><td class="mono">' +
            esc(formatTime12(rec.checkIn)) + '</td><td class="mono">' + esc(formatTime12(rec.checkOut)) + '</td><td>' +
            renderStatusBadge(rec.status) + '</td><td>' + esc(rec.remark || '-') + '</td></tr>').join('')
            : '<tr><td colspan="6" class="mut" style="text-align:center;padding:14px;">Tiada rekod dalam tempoh ini.</td></tr>') + '</table>';
      }
      return '<div class="report-sheet">' +
        '<div class="rep-head"><img class="rep-logo" src="LOGO_SMK_JUGRA.JPG" alt="Logo SMK Jugra"><div>' +
        '<h2>LAPORAN KEHADIRAN PENUH</h2><div class="mono" style="font-size:12px;">' + esc(state.cms.schoolName) + ' (' + esc(state.cms.schoolCode) + ')</div></div></div>' +
        '<div class="rep-meta">Tempoh: <strong>' + esc(data.label) + '</strong><br>Skop: ' + esc(scopeLabel) +
        '<br>Dijana: ' + esc(formatDateLong(new Date())) + ', ' + esc(formatClock12(new Date())) +
        '<br>Sumber: ' + (state.gasUrl && state.idToken ? 'Google Sheets (GAS) + tempatan' : 'Tempatan (mod ujian)') +
        ' · Hari bekerja (Isnin–Jumaat): ' + data.workingDates.length + ' hari</div>' +
        '<h3>Ringkasan Individu</h3><div style="overflow-x:auto;"><table>' + headRow + bodyRows + '</table></div>' +
        '<p class="small">Kod: H=Hadir · Lw=Lewat · UR=Urusan Rasmi · KB=Kursus/Bengkel · CRK · MC=Cuti Sakit · CB=Cuti Bersebab · TB=Tidak Hadir (Tidak Bersebab)</p>' +
        '<h3>Matriks Harian</h3><div style="overflow-x:auto;"><table class="rep-matrix"><tr><th class="lft">ID</th><th class="lft">Nama</th>' + dateHeads + '</tr>' + matrixRows + '</table></div>' +
        detail + '</div>';
    }
    function renderReportPreview() {
      const data = computeReportData();
      document.getElementById('rep-period-label').textContent = 'TEMPOH: ' + data.label + '  •  ' + data.allDates.length + ' hari kalendar, ' + data.workingDates.length + ' hari bekerja (Isnin–Jumaat)';
      const htmlSheet = renderReportSheetHTML(data);
      document.getElementById('report-preview').innerHTML = htmlSheet;
      document.getElementById('print-report-area').innerHTML = htmlSheet;
      return data;
    }
    function onReportParams() {
      const mode = document.getElementById('rep-mode').value;
      const scope = document.getElementById('rep-scope').value;
      document.getElementById('rep-week-wrap').classList.toggle('hidden', mode !== 'minggu');
      document.getElementById('rep-month-wrap').classList.toggle('hidden', mode !== 'bulan');
      document.getElementById('rep-range-wrap').classList.toggle('hidden', mode !== 'range');
      document.getElementById('rep-to-wrap').classList.toggle('hidden', mode !== 'range');
      const isIndiv = scope === 'individu';
      document.getElementById('rep-individual-wrap').classList.toggle('hidden', !isIndiv);
      document.getElementById('rep-staff-wrap').classList.toggle('hidden', !isIndiv);
      renderReportPreview();
    }
    function populateReportStaffOptions(q) {
      const sel = document.getElementById('rep-staff');
      const query = (q || '').toLowerCase();
      const filtered = state.users.filter(u =>
        u.name.toLowerCase().includes(query) || u.id.toLowerCase().includes(query) || u.position.toLowerCase().includes(query));
      const current = sel.value;
      sel.innerHTML = filtered.map(u =>
        `<option value="${u.id}">${u.id} — ${esc(u.name)} (${esc(u.category)} • ${esc(u.session)})</option>`).join('');
      if (filtered.some(u => u.id === current)) sel.value = current;
    }
    function initReportPanel() {
      const today = new Date();
      const weekEl = document.getElementById('rep-week');
      if (weekEl && !weekEl.value) {
        const info = isoWeekInfo(today);
        weekEl.value = info.year + '-W' + String(info.week).padStart(2, '0');
      }
      const monthEl = document.getElementById('rep-month');
      if (monthEl && !monthEl.value) monthEl.value = today.getFullYear() + '-' + String(today.getMonth() + 1).padStart(2, '0');
      const fromEl = document.getElementById('rep-from');
      if (fromEl && !fromEl.value) fromEl.value = isoOfDate(new Date(today.getFullYear(), today.getMonth(), 1));
      const toEl = document.getElementById('rep-to');
      if (toEl && !toEl.value) toEl.value = isoOfDate(new Date(today.getFullYear(), today.getMonth() + 1, 0));
      populateReportStaffOptions(document.getElementById('rep-staff-search').value || '');
      onReportParams();
    }
    function printReport() {
      renderReportPreview();
      document.body.classList.add('printing-report');
      const cleanup = () => document.body.classList.remove('printing-report');
      window.onafterprint = cleanup;
      try { window.print(); } catch (e) { /* persekitaran ujian */ }
      setTimeout(cleanup, 1200);
      logTelemetry('ADMIN_ACTION', 'PRINT_REPORT_PDF', 'SUCCESS', document.getElementById('rep-period-label').textContent);
    }

    // ----- Pembina .xlsx minimum (ZIP stored + inlineStr, tanpa pustaka luar) -----
    function crc32(bytes) {
      let table = crc32._t;
      if (!table) {
        table = crc32._t = [];
        for (let n = 0; n < 256; n++) {
          let c = n;
          for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
          table[n] = c >>> 0;
        }
      }
      let crc = 0xFFFFFFFF;
      for (let i = 0; i < bytes.length; i++) crc = table[(crc ^ bytes[i]) & 0xFF] ^ (crc >>> 8);
      return (crc ^ 0xFFFFFFFF) >>> 0;
    }
    function zipStored(files) {
      const enc = { encode: (typeof TextEncoder !== 'undefined')
        ? (s => new TextEncoder().encode(s))
        : (s => { const bin = unescape(encodeURIComponent(s)); const a = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i); return a; }) };
      const chunks = [], centrals = [];
      let offset = 0;
      const now = new Date();
      const dosTime = ((now.getHours() & 31) << 11) | ((now.getMinutes() & 63) << 5) | ((Math.floor(now.getSeconds() / 2)) & 31);
      const dosDate = (((Math.max(1980, now.getFullYear()) - 1980) & 127) << 9) | (((now.getMonth() + 1) & 15) << 5) | (now.getDate() & 31);
      files.forEach(f => {
        const data = enc.encode(f.data);
        const nameBytes = enc.encode(f.name);
        const crc = crc32(data);
        const lh = new DataView(new ArrayBuffer(30));
        lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true); lh.setUint16(6, 0x0800, true);
        lh.setUint16(8, 0, true); lh.setUint16(10, dosTime, true); lh.setUint16(12, dosDate, true);
        lh.setUint32(14, crc, true); lh.setUint32(18, data.length, true); lh.setUint32(22, data.length, true);
        lh.setUint16(26, nameBytes.length, true); lh.setUint16(28, 0, true);
        chunks.push(new Uint8Array(lh.buffer), nameBytes, data);
        const ch = new DataView(new ArrayBuffer(46));
        ch.setUint32(0, 0x02014b50, true); ch.setUint16(4, 20, true); ch.setUint16(6, 20, true);
        ch.setUint16(8, 0x0800, true); ch.setUint16(10, 0, true); ch.setUint16(12, dosTime, true);
        ch.setUint16(14, dosDate, true); ch.setUint32(16, crc, true); ch.setUint32(20, data.length, true);
        ch.setUint32(24, data.length, true); ch.setUint16(28, nameBytes.length, true);
        ch.setUint32(42, offset, true);
        centrals.push(new Uint8Array(ch.buffer), nameBytes);
        offset += 30 + nameBytes.length + data.length;
      });
      const centralSize = centrals.reduce((s, c) => s + c.length, 0);
      const end = new DataView(new ArrayBuffer(22));
      end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
      end.setUint32(12, centralSize, true); end.setUint32(16, offset, true);
      return new Blob([...chunks, ...centrals, new Uint8Array(end.buffer)],
        { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    }
    function xmlEsc(s) {
      return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function xlsxCellRef(col, row) {
      let s = '', n = col + 1;
      while (n > 0) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); }
      return s + row;
    }
    function sheetXml(rows, widths, freezeRows) {
      const cols = (widths || []).map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('');
      let body = '';
      rows.forEach((row, ri) => {
        const r = ri + 1;
        let cells = '';
        (row || []).forEach((cell, ci) => {
          if (cell === null || cell === undefined || cell === '') return;
          let v = cell, st = 0;
          if (cell && typeof cell === 'object') { v = cell.v; st = cell.s || 0; }
          const ref = xlsxCellRef(ci, r);
          const styleAttr = st ? ` s="${st}"` : '';
          if (typeof v === 'number') cells += `<c r="${ref}"${styleAttr}><v>${v}</v></c>`;
          else cells += `<c r="${ref}" t="inlineStr"${styleAttr}><is><t xml:space="preserve">${xmlEsc(v)}</t></is></c>`;
        });
        body += `<row r="${r}">${cells}</row>`;
      });
      const pane = freezeRows
        ? `<sheetViews><sheetView workbookViewId="0"><pane ySplit="${freezeRows}" topLeftCell="A${freezeRows + 1}" activePane="bottomLeft" state="frozen"/><selection pane="bottomLeft" activeCell="A${freezeRows + 1}" sqref="A${freezeRows + 1}"/></sheetView></sheetViews>`
        : '<sheetViews><sheetView workbookViewId="0"/></sheetViews>';
      return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><dimension ref="A1:${xlsxCellRef(Math.max(0, (widths || []).length - 1), rows.length)}"/>${pane}<sheetFormatPr defaultRowHeight="15"/><cols>${cols}</cols><sheetData>${body}</sheetData></worksheet>`;
    }
    function buildReportWorkbook(data) {
      const c = (v, s) => ({ v, s: s || 0 });
      const scopeLabel = data.scope === 'individu' && data.rows[0] ? ('Individu: ' + data.rows[0].u.id + ' — ' + data.rows[0].u.name) : 'Semua warga (' + data.rows.length + ' orang)';
      // Sheet 1: Ringkasan
      const sumRows = [
        [c(state.cms.schoolName + ' (' + state.cms.schoolCode + ')', 1)],
        [c('LAPORAN KEHADIRAN PENUH — e-Hadir SMK Jugra', 2)],
        ['Tempoh: ' + data.label],
        ['Skop: ' + scopeLabel],
        ['Dijana: ' + formatDateLong(new Date()) + ', ' + formatClock12(new Date())],
        []
      ];
      const sumHead = ['ID', 'Nama', 'Jawatan', 'Kategori', 'Sesi', 'PPKI', 'Hadir', 'Lewat', 'Urusan Rasmi', 'Kursus/Bengkel', 'CRK', 'Cuti Sakit (MC)', 'Cuti Bersebab', 'Tidak Hadir (Tidak Bersebab)', 'Belum Direkod', 'Hari Direkod'];
      sumRows.push(sumHead.map(h => c(h, 5)));
      data.rows.forEach(r => {
        const ct = r.counts;
        sumRows.push([r.u.id, r.u.name, r.u.position, r.u.category, r.u.session, r.u.ppki ? 'PPKI' : '',
          ct['Hadir'], ct['Lewat'], ct['Urusan Rasmi'], ct['Kursus / Bengkel'], ct['CRK'], ct['Cuti Sakit (MC)'],
          ct['Cuti Bersebab'], ct['Tidak Hadir (Tidak Bersebab)'], ct['Belum Direkod'], Object.keys(r.byDate).length]);
      });
      // Sheet 2: Rekod Harian
      const dayRows = [
        [c(state.cms.schoolName + ' (' + state.cms.schoolCode + ')', 1)],
        [c('REKOD HARIAN — ' + data.label, 3)],
        []
      ];
      dayRows.push(['Tarikh', 'Hari', 'ID', 'Nama', 'Jawatan', 'Masuk', 'Keluar', 'Status', 'Catatan'].map(h => c(h, 5)));
      data.daily.forEach(d => {
        dayRows.push([d.date, formatDateLong(d.date).split(',')[0], d.u.id, d.u.name, d.u.position,
          formatTime12(d.rec.checkIn), formatTime12(d.rec.checkOut), d.rec.status, d.rec.remark || '']);
      });
      if (!data.daily.length) dayRows.push(['Tiada rekod dalam tempoh ini']);
      // Sheet 3: Matriks
      const mxRows = [
        [c('MATRIKS KEHADIRAN HARIAN', 2)],
        ['Tempoh: ' + data.label + '  •  Kod: H=Hadir, Lw=Lewat, UR=Urusan Rasmi, KB=Kursus/Bengkel, CRK, MC, CB=Cuti Bersebab, TB=Tidak Bersebab'],
        []
      ];
      mxRows.push([c('ID', 5), c('Nama', 5), ...data.allDates.map(ds => c(ds, 5))]);
      mxRows.push(['', '', ...data.allDates.map(ds => DAYS_MS_MON[(new Date(ds + 'T00:00:00').getDay() + 6) % 7].slice(0, 2).toUpperCase())]);
      data.rows.forEach(r => {
        mxRows.push([r.u.id, r.u.name, ...data.allDates.map(ds => {
          const rec = r.byDate[ds];
          return rec ? c(reportStatusCode(rec.status), 4) : c('–', 4);
        })]);
      });
      const sheets = [
        { name: 'Ringkasan', xml: sheetXml(sumRows, [10, 36, 34, 11, 9, 9, 8, 8, 12, 13, 8, 14, 12, 16, 12, 12], 6) },
        { name: 'Rekod Harian', xml: sheetXml(dayRows, [12, 10, 9, 34, 30, 12, 12, 24, 42], 4) },
        { name: 'Matriks', xml: sheetXml(mxRows, [10, 34, ...data.allDates.map(() => 7)], 4) }
      ];
      const contentTypes = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' +
        sheets.map((s, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('') +
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>';
      const rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>';
      const wbRels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        sheets.map((s, i) => `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('') +
        `<Relationship Id="rId${sheets.length + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`;
      const workbook = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' +
        sheets.map((s, i) => `<sheet name="${xmlEsc(s.name)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('') + '</sheets></workbook>';
      const styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
        '<fonts count="4"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font><font><b/><sz val="14"/><color rgb="FF0F2537"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FF0F2537"/><name val="Calibri"/></font></fonts>' +
        '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0F2537"/><bgColor indexed="64"/></patternFill></fill></fills>' +
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>' +
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
        '<cellXfs count="6"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>' +
        '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>' +
        '<xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1"/>' +
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>' +
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="center"/></xf>' +
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf></cellXfs>' +
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
      const files = [
        { name: '[Content_Types].xml', data: contentTypes },
        { name: '_rels/.rels', data: rels },
        { name: 'xl/workbook.xml', data: workbook },
        { name: 'xl/_rels/workbook.xml.rels', data: wbRels },
        ...sheets.map((s, i) => ({ name: `xl/worksheets/sheet${i + 1}.xml`, data: s.xml })),
        { name: 'xl/styles.xml', data: styles }
      ];
      return zipStored(files);
    }
    function downloadReportExcel() {
      const data = computeReportData();
      const blob = buildReportWorkbook(data);
      const modeName = data.mode === 'minggu' ? 'Minggu' : (data.mode === 'bulan' ? 'Bulan' : 'Julat');
      const who = data.scope === 'individu' && data.rows[0] ? '_' + data.rows[0].u.id : '_SemuaWarga';
      const filename = 'Laporan_Kehadiran_SMK_Jugra_' + modeName + '_' + data.from + '_ke_' + data.to + who + '.xlsx';
      triggerDownload(blob, filename, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
      logTelemetry('ADMIN_ACTION', 'EXPORT_REPORT_EXCEL', 'SUCCESS', filename);
      toast('Excel dimuat turun: ' + filename);
    }

'''
    html = rep(html, "    // --- INFRASTRUCTURE CONFIG MODAL ---",
               report_js + "\n    // --- INFRASTRUCTURE CONFIG MODAL ---", "report-js")

    # ---------- 17. Gerbang peranan ruang kerja (selepas log masuk GAS sahaja) ----------
    html = rep(html, "      selectedCalDate: ''\n    };",
               "      selectedCalDate: '',\n      verifiedRole: sessionStorage.getItem('ehadir_verified_role') || ''\n    };",
               "state-verified-role")
    gate_helpers = r'''
    // Gerbang peranan: hanya aktif selepas log masuk GAS yang disahkan (verifiedRole).
    // Mod tempatan (tiada verifiedRole) kekal terbuka untuk ujian/test-bed sahaja.
    function defaultWorkspaceForRole() {
      if (state.verifiedRole === 'admin') return 'admin';
      if (state.verifiedRole === 'developer') return 'dev';
      return 'staff';
    }
    function canAccessWorkspace(ws) {
      if (!state.verifiedRole) return true;
      if (state.verifiedRole === 'developer') return true;
      if (state.verifiedRole === 'admin') return ws === 'staff' || ws === 'admin';
      return ws === 'staff'; // teacher
    }
    function applyRoleWorkspaceGates() {
      document.querySelectorAll('button[onclick*="enterWorkspace"]').forEach(btn => {
        const m = (btn.getAttribute('onclick') || '').match(/enterWorkspace\('(\w+)'\)/);
        if (!m) return;
        const hide = !!state.verifiedRole && !canAccessWorkspace(m[1]);
        btn.classList.toggle('hidden', hide);
        btn.disabled = hide;
      });
    }

'''
    html = rep(html, "    function sessionPolicy(u) {", gate_helpers + "    function sessionPolicy(u) {", "role-gate-helpers")
    html = rep(html, "    function enterWorkspace(ws) {\n      state.workspace = ws;",
               "    function enterWorkspace(ws) {\n"
               "      if (!canAccessWorkspace(ws)) {\n"
               "        logTelemetry('SECURITY_ALERT', 'ENTER_WORKSPACE_DENIED', 'DENIED', 'Peranan ' + state.verifiedRole + ' cuba membuka ruang kerja ' + ws);\n"
               "        toast('Akses ditolak: peranan anda tidak dibenarkan membuka ruang kerja ' + ws.toUpperCase() + '.', true);\n"
               "        ws = defaultWorkspaceForRole();\n"
               "      }\n"
               "      state.workspace = ws;",
               "role-gate-enter")
    html = rep(html, "      state.workspace = ws;\n      try { history.replaceState",
               "      state.workspace = ws;\n      applyRoleWorkspaceGates();\n      try { history.replaceState",
               "role-gate-apply-on-enter")
    html = rep(html, "        sessionStorage.setItem('ehadir_id_token', res.credential);",
               "        sessionStorage.setItem('ehadir_id_token', res.credential);\n"
               "        state.verifiedRole = (data.user && data.user.role) || 'teacher';\n"
               "        sessionStorage.setItem('ehadir_verified_role', state.verifiedRole);",
               "role-set-on-login")
    html = rep(html, "      state.idToken = '';\n      sessionStorage.removeItem('ehadir_id_token');",
               "      state.idToken = '';\n      state.verifiedRole = '';\n      sessionStorage.removeItem('ehadir_id_token');\n      sessionStorage.removeItem('ehadir_verified_role');\n      applyRoleWorkspaceGates();",
               "role-clear-on-signout")
    html = rep(html, "      renderAllTakwim();\n      setInterval(() => { if (state.workspace === 'dev') { renderSystemDashboard(); renderDevRoleDashboards(); } }, 5000);",
               "      renderAllTakwim();\n      applyRoleWorkspaceGates();\n      setInterval(() => { if (state.workspace === 'dev') { renderSystemDashboard(); renderDevRoleDashboards(); } }, 5000);",
               "role-gate-init")

    # ---------- 18. Dua URL GAS: Staff/Guru & Pentadbir/AKP (pentadbir boleh guna URL sama) ----------
    html = rep(html,
               '        <div class="fld">\n'
               '          <label>2. Google Apps Script Web App URL (Deployment /exec)</label>\n'
               '          <input type="url" id="cfg-gas-url" placeholder="https://script.google.com/macros/s/.../exec" />\n'
               '        </div>',
               '        <div class="fld">\n'
               '          <label>2. GAS URL Staff/Guru (login, check-in/out, status khas, telemetri)</label>\n'
               '          <input type="url" id="cfg-gas-url" placeholder="https://script.google.com/macros/s/.../exec" />\n'
               '        </div>\n'
               '        <div class="fld">\n'
               '          <label>3. GAS URL Pentadbir/AKP (tindakan ADMIN_* &amp; telemetri Dev) — hanya peranti pentadbir/Dev</label>\n'
               '          <input type="url" id="cfg-gas-url-admin" placeholder="Kosongkan untuk guna URL Staff/Guru yang sama" />\n'
               '          <span class="mut" style="font-size:11px;">Staf biasa hanya perlu URL Staff/Guru. Pentadbir boleh guna URL yang sama, atau URL deployment kedua daripada projek Code.gs yang sama.</span>\n'
               '        </div>',
               "cfg-dual-gas-url")
    html = rep(html, "      GAS_URL: 'ehadir_jugra_gas_url',",
               "      GAS_URL: 'ehadir_jugra_gas_url',\n      GAS_URL_ADMIN: 'ehadir_jugra_gas_url_admin',", "key-gas-url-admin")
    html = rep(html, "      gasUrl: localStorage.getItem(KEYS.GAS_URL) || '',",
               "      gasUrl: localStorage.getItem(KEYS.GAS_URL) || '',\n      gasUrlAdmin: localStorage.getItem(KEYS.GAS_URL_ADMIN) || '',", "state-gas-url-admin")
    html = rep(html, "        document.getElementById('cfg-gas-url').value = state.gasUrl;",
               "        document.getElementById('cfg-gas-url').value = state.gasUrl;\n"
               "        document.getElementById('cfg-gas-url-admin').value = state.gasUrlAdmin;", "cfg-open-admin-url")
    html = rep(html, "      state.gasUrl = document.getElementById('cfg-gas-url').value.trim();",
               "      state.gasUrl = document.getElementById('cfg-gas-url').value.trim();\n"
               "      state.gasUrlAdmin = document.getElementById('cfg-gas-url-admin').value.trim();", "cfg-save-admin-url")
    html = rep(html, "      localStorage.setItem(KEYS.GAS_URL, state.gasUrl);",
               "      localStorage.setItem(KEYS.GAS_URL, state.gasUrl);\n"
               "      localStorage.setItem(KEYS.GAS_URL_ADMIN, state.gasUrlAdmin);", "cfg-save-admin-local")
    html = rep(html, "      localStorage.removeItem(KEYS.GAS_URL);\n      state.clientId = '';\n      state.gasUrl = '';",
               "      localStorage.removeItem(KEYS.GAS_URL);\n      localStorage.removeItem(KEYS.GAS_URL_ADMIN);\n      state.clientId = '';\n      state.gasUrl = '';\n      state.gasUrlAdmin = '';", "cfg-clear-admin-url")
    dual_helpers = r'''
    function gasUrlForAction(action) {
      const isAdminAction = /^(ADMIN_)/.test(action) || action === 'FETCH_TELEMETRY';
      return (isAdminAction && state.gasUrlAdmin) ? state.gasUrlAdmin : state.gasUrl;
    }

'''
    html = rep(html, "    async function callGAS(action, payload = {}, tokenOverride = null) {",
               dual_helpers + "    async function callGAS(action, payload = {}, tokenOverride = null) {", "dual-url-helper")
    html = rep(html, "      if (!state.gasUrl) throw new Error('URL Google Apps Script belum ditetapkan.');",
               "      const gasUrl = gasUrlForAction(action);\n      if (!gasUrl) throw new Error('URL Google Apps Script belum ditetapkan.');", "dual-url-check")
    html = rep(html, "      const resp = await fetch(state.gasUrl, {",
               "      const resp = await fetch(gasUrl, {", "dual-url-fetch")
    html = rep(html, "      if (!state.gasUrl || !state.idToken) return true;",
               "      if (!gasUrlForAction(action) || !state.idToken) return true;", "dual-url-sync-gate")
    html = rep(html, "      if (state.clientId && state.gasUrl) {",
               "      if (state.clientId && (state.gasUrl || state.gasUrlAdmin)) {", "dual-url-infra-ui")
    html = rep(html, "      if (!state.gasUrl) return toast('URL GAS belum ditetapkan. Memaparkan log tempatan.', true);",
               "      if (!gasUrlForAction('FETCH_TELEMETRY')) return toast('URL GAS belum ditetapkan. Memaparkan log tempatan.', true);", "dual-url-pull-guard")

    # ---------- 19. Pentadbir betulkan/padam rekod tersalah key-in (masa Masuk/Keluar + padam) ----------
    html = rep(html,
               '        <div class="fld">\n'
               '          <label>Catatan Pengesahan Pentadbir *</label>\n'
               '          <input type="text" id="ovr-remark" required placeholder="Sebab perubahan / pengesahan pentadbir" />\n'
               '        </div>\n'
               '        <div style="display:flex;justify-content:flex-end;gap:8px;">',
               '        <div class="g2" style="gap:8px;">\n'
               '          <div class="fld"><label>Masa Masuk (betulkan jika salah tekan)</label><input type="time" id="ovr-in" /></div>\n'
               '          <div class="fld"><label>Masa Keluar</label><input type="time" id="ovr-out" /></div>\n'
               '        </div>\n'
               '        <p class="mut" style="font-size:11px;margin-bottom:10px;">Kosongkan masa untuk memadamkan nilai itu. Paparan laporan adalah 12-jam AM/PM.</p>\n'
               '        <div class="fld">\n'
               '          <label>Catatan Pengesahan Pentadbir *</label>\n'
               '          <input type="text" id="ovr-remark" required placeholder="Sebab perubahan / pengesahan pentadbir" />\n'
               '        </div>\n'
               '        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">\n'
               '          <button type="button" class="danger" onclick="deleteAdminRecord()">[PADAM REKOD INI]</button>\n'
               '          <div style="display:flex;gap:8px;">',
               "ovr-time-fields")
    # Tutup div butang asal dengan struktur baharu (BATAL/SAHKAN kekal di div dalaman)
    html = rep(html,
               '          <button type="button" onclick="closeModal(\'modal-override\')">BATAL</button>\n'
               '          <button type="submit" class="primary">SAHKAN PERUBAHAN</button>\n'
               '        </div>\n'
               '      </form>',
               '            <button type="button" onclick="closeModal(\'modal-override\')">BATAL</button>\n'
               '            <button type="submit" class="primary">SAHKAN PERUBAHAN</button>\n'
               '          </div>\n'
               '        </div>\n'
               '      </form>',
               "ovr-button-structure")
    html = rep(html, "      document.getElementById('ovr-meta').textContent = `${u.position} • TARIKH: ${date}`;",
               "      document.getElementById('ovr-meta').textContent = `${u.position} • TARIKH: ${date}`;\n"
               "      const existingRec = state.attendance.find(a => a.staffId === u.id && a.date === date);\n"
               "      document.getElementById('ovr-in').value = (existingRec && existingRec.checkIn) || '';\n"
               "      document.getElementById('ovr-out').value = (existingRec && existingRec.checkOut) || '';\n"
               "      if (existingRec) document.getElementById('ovr-status').value = existingRec.status;",
               "ovr-populate-times")
    html = rep(html,
               "      const remark = document.getElementById('ovr-remark').value.trim();\n"
               "      const u = state.users.find(x => x.id === staffId);",
               "      const remark = document.getElementById('ovr-remark').value.trim();\n"
               "      const checkInVal = document.getElementById('ovr-in').value;\n"
               "      const checkOutVal = document.getElementById('ovr-out').value;\n"
               "      if (checkInVal && checkOutVal && checkOutVal < checkInVal) return toast('Masa Keluar tidak boleh sebelum Masa Masuk.', true);\n"
               "      const u = state.users.find(x => x.id === staffId);",
               "ovr-read-times")
    html = rep(html,
               "      if (rec) {\n"
               "        rec.status = status;\n"
               "        rec.remark = `[Admin] ${remark}`;\n"
               "      } else {",
               "      if (rec) {\n"
               "        rec.status = status;\n"
               "        rec.checkIn = checkInVal;\n"
               "        rec.checkOut = checkOutVal;\n"
               "        rec.remark = `[Admin] ${remark}`;\n"
               "      } else {",
               "ovr-existing-times")
    html = rep(html,
               "          checkIn: status === 'Hadir' ? (u ? sessionPolicy(u).in : state.cms.officialTimeIn) : '',\n"
               "          checkOut: '',",
               "          checkIn: checkInVal || (status === 'Hadir' ? (u ? sessionPolicy(u).in : state.cms.officialTimeIn) : ''),\n"
               "          checkOut: checkOutVal,",
               "ovr-new-times")
    html = rep(html, "      document.getElementById('ovr-remark').value = '';",
               "      document.getElementById('ovr-remark').value = '';\n"
               "      document.getElementById('ovr-in').value = '';\n"
               "      document.getElementById('ovr-out').value = '';",
               "ovr-clear-times")
    html = rep(html,
               "      await syncToGas('ADMIN_SET_ATTENDANCE', { staffId, email: u?.email || '', date, status, remark, checkIn: status === 'Hadir' ? (u ? sessionPolicy(u).in : '') : '' });",
               "      const finalRec = state.attendance.find(a => a.staffId === staffId && a.date === date) || {};\n"
               "      await syncToGas('ADMIN_SET_ATTENDANCE', { staffId, email: u?.email || '', date, status, remark, checkIn: finalRec.checkIn || '', checkOut: finalRec.checkOut || '' });",
               "ovr-sync-times")
    delete_js = r'''
    async function deleteAdminRecord() {
      const staffId = document.getElementById('ovr-id').value;
      const date = document.getElementById('adm-filter-date').value || getTodayISO();
      const remark = document.getElementById('ovr-remark').value.trim();
      if (!remark) return toast('Sila isi Catatan Pengesahan Pentadbir terlebih dahulu sebagai sebab padam.', true);
      const u = state.users.find(x => x.id === staffId);
      const rec = state.attendance.find(a => a.staffId === staffId && a.date === date);
      if (!rec) return toast('Tiada rekod untuk dipadamkan pada tarikh ini.', true);
      if (!confirm('Padam rekod ' + staffId + ' pada ' + date + '?\nTindakan ini tidak boleh diundur dan akan direkodkan dalam telemetri.')) return;
      state.attendance = state.attendance.filter(a => !(a.staffId === staffId && a.date === date));
      saveLocalStore();
      document.getElementById('ovr-remark').value = '';
      document.getElementById('ovr-in').value = '';
      document.getElementById('ovr-out').value = '';
      closeModal('modal-override');
      await syncToGas('ADMIN_DELETE_ATTENDANCE', { staffId, email: u?.email || '', date, remark });
      logTelemetry('ADMIN_ACTION', 'DELETE_ATTENDANCE', 'SUCCESS', 'Padam rekod [' + staffId + '] ' + date + ' — ' + remark);
      toast('Rekod [' + staffId + '] pada ' + date + ' telah dipadamkan.');
      renderAdminMonitor();
      if (state.activeStaffId === staffId) renderStaffView();
    }

'''
    html = rep(html, "    async function submitAdminOverride(e) {", delete_js + "    async function submitAdminOverride(e) {", "ovr-delete-fn")

    # ---------- 20. Production lock: URL GAS dikonfigurasi -> wajib log masuk Gmail sebelum mana-mana ruang kerja ----------
    html = rep(html,
               '      <div class="box">\n'
               '        <div class="box-head">\n'
               '          <strong class="mono">02 // AKSES TERUS RUANG KERJA (3 MODUL TERAS)</strong>',
               '      <div class="box" id="direct-access-box">\n'
               '        <div class="box-head">\n'
               '          <strong class="mono">02 // AKSES TERUS RUANG KERJA (3 MODUL TERAS)</strong>',
               "direct-access-box-id")
    html = rep(html,
               "    function canAccessWorkspace(ws) {\n"
               "      if (!state.verifiedRole) return true;",
               "    function isProductionMode() { return !!(state.gasUrl || state.gasUrlAdmin); }\n"
               "    function canAccessWorkspace(ws) {\n"
               "      if (ws === 'auth') return true;\n"
               "      if (!state.verifiedRole) return !isProductionMode();",
               "production-lock-can-access")
    html = rep(html, "        ws = defaultWorkspaceForRole();",
               "        ws = (!state.verifiedRole && isProductionMode()) ? 'auth' : defaultWorkspaceForRole();",
               "production-lock-redirect-auth")
    html = rep(html,
               "    function applyRoleWorkspaceGates() {\n"
               "      document.querySelectorAll('button[onclick*=\"enterWorkspace\"]').forEach(btn => {\n"
               "        const m = (btn.getAttribute('onclick') || '').match(/enterWorkspace\\('(\\w+)'\\)/);\n"
               "        if (!m) return;\n"
               "        const hide = !!state.verifiedRole && !canAccessWorkspace(m[1]);\n"
               "        btn.classList.toggle('hidden', hide);\n"
               "        btn.disabled = hide;\n"
               "      });\n"
               "    }",
               "    function applyRoleWorkspaceGates() {\n"
               "      const productionUnlocked = isProductionMode() && !state.verifiedRole;\n"
               "      document.querySelectorAll('button[onclick*=\"enterWorkspace\"]').forEach(btn => {\n"
               "        const m = (btn.getAttribute('onclick') || '').match(/enterWorkspace\\('(\\w+)'\\)/);\n"
               "        if (!m) return;\n"
               "        const hide = productionUnlocked ? (m[1] !== 'auth') : (!!state.verifiedRole && !canAccessWorkspace(m[1]));\n"
               "        btn.classList.toggle('hidden', hide);\n"
               "        btn.disabled = hide;\n"
               "      });\n"
               "      const directBox = document.getElementById('direct-access-box');\n"
               "      if (directBox) directBox.classList.toggle('hidden', productionUnlocked);\n"
               "    }",
               "production-lock-gates")

    # ---------- 15. Logo rasmi SMK Jugra dalam PWA ----------
    html = rep(html, '<link rel="manifest" href="manifest.webmanifest" />',
               '<link rel="manifest" href="manifest.webmanifest" />\n'
               '  <link rel="icon" type="image/jpeg" href="LOGO_SMK_JUGRA.JPG" />',
               "logo-favicon")
    html = rep(html, '<span class="mk"><i></i></span>',
               '<span class="mk-logo"><img src="LOGO_SMK_JUGRA.JPG" alt="Logo rasmi SMK Jugra" width="44" height="47" /></span>',
               "logo-header")

    # ---------- Tulis output ----------
    OUT_HTML.write_text(html, encoding="utf-8")

    m_css = re.search(r'<style id="theme-css">(.*?)</style>', html, re.S)
    if not m_css:
        fail("theme-css tidak ditemui dalam output")
    css = ("/* e-Hadir SMK Jugra — theme.css (diekstrak automatik daripada index.html oleh build_final.py)\n"
           "   Tema: GELAP (default) / CERAH / MERAH via [data-theme]. Sifar rangka kerja CSS luaran. */\n"
           + m_css.group(1).strip() + "\n")
    OUT_CSS.write_text(css, encoding="utf-8")

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "email", "name", "role", "position", "createdAt", "category", "session", "ppki"])
    for u in staff:
        w.writerow([u["id"], u["email"], u["name"], u["role"], u["position"], "2026-11-03T00:00:00+08:00", u["category"], u["session"], "TRUE" if u["ppki"] else "FALSE"])
    OUT_SEED.write_text(buf.getvalue(), encoding="utf-8")

    # ---------- Semakan sintaks ----------
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)
    core = [s for s in scripts if "OFFICIAL_SMK_JUGRA_STAFF" in s]
    if len(core) != 1:
        fail(f"skrip teras dijumpai {len(core)} (dijangka 1)")
    tmp_js = Path("/tmp/opencode/ehadir-final-core.js")
    tmp_js.parent.mkdir(parents=True, exist_ok=True)
    tmp_js.write_text(core[0], encoding="utf-8")
    r = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
    if r.returncode != 0:
        fail("node --check core JS gagal:\n" + r.stderr[:3000])
    tmp_gs = Path("/tmp/opencode/ehadir-final-code.js")
    shutil.copy(CODEGS, tmp_gs)
    # node --check hanya terima .js — salin kandungan dengan nama .js
    tmp_gs.write_text(CODEGS.read_text(encoding="utf-8"), encoding="utf-8")
    r = subprocess.run(["node", "--check", str(tmp_gs)], capture_output=True, text=True)
    if r.returncode != 0:
        fail("node --check Code.gs gagal:\n" + r.stderr[:3000])

    print(f"SIAP: {OUT_HTML} ({OUT_HTML.stat().st_size/1024:.0f} KB)")
    print(f"      {OUT_CSS} ({len(staff)} warga diekstrak temanya)")
    print(f"      {OUT_SEED} ({len(staff)} baris)")
    print("Semakan sintaks core JS + Code.gs: OK")


if __name__ == "__main__":
    main()
