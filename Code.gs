/**
 * ============================================================================
 * BACKEND GOOGLE APPS SCRIPT — e-HADIR SMK JUGRA (BEA1066)
 * ============================================================================
 * Seni Bina Keselamatan & Data:
 * 1. Pengesahan Google ID Token (JWT) melalui Google TokenInfo API.
 * 2. Kawalan Akses Berasaskan Peranan (RBAC):
 *    - "teacher"   : Hanya boleh membaca/menulis rekod kehadiran miliknya sendiri.
 *    - "admin"     : Mengurus direktori Gmail, memantau kehadiran & CMS sekolah.
 *    - "developer" : Mengakses strim telemetri, audit keselamatan & ralat.
 * 3. Pengesanan Cubaan Akses Luar (Intrusion Detection):
 *    - Gmail yang tidak wujud dalam tab "Users" disekat serta-merta dan
 *      direkodkan sebagai SECURITY_ALERT / DENIED dalam TelemetryLogs.
 *
 * Tab Google Sheets yang dijangka:
 * - Users          : id | email | name | role | position | createdAt | category | session | ppki
 *                    (import Users_SEED_130.csv untuk 130 warga SMK Jugra)
 * - Attendance     : recordId | email | date | checkIn | checkOut | status | remark | updatedAt
 * - CMS_Config     : key | value   (identiti sekolah, polisi masa, pengumuman, qrToken)
 * - TelemetryLogs  : logId | timestamp | actorEmail | actorRole | category | eventName | outcome | details
 *
 * Langkah deploy ringkas: lihat README.md dalam folder ini.
 * ============================================================================
 */

const SHEETS = {
  USERS: 'Users',
  ATTENDANCE: 'Attendance',
  CMS: 'CMS_Config',
  TELEMETRY: 'TelemetryLogs'
};

/**
 * Mencipta struktur pangkalan data Google Sheets secara automatik.
 * Jika tab Users kosong, pemilik spreadsheet didaftarkan sebagai admin pertama.
 */
function initializeDatabase() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  let userSheet = ss.getSheetByName(SHEETS.USERS);
  if (!userSheet) {
    userSheet = ss.insertSheet(SHEETS.USERS);
    userSheet.appendRow(['id', 'email', 'name', 'role', 'position', 'createdAt', 'category', 'session', 'ppki']);
    userSheet.getRange('A1:I1').setFontWeight('bold').setBackground('#0f172a').setFontColor('#ffffff');

    const ownerEmail = Session.getEffectiveUser().getEmail().toLowerCase();
    if (ownerEmail) {
      userSheet.appendRow(['ADM-001', ownerEmail, 'Pentadbir Utama', 'admin', 'Pentadbir Sistem', new Date().toISOString(), 'AKP', 'PG', false]);
    }
  }

  let attSheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  if (!attSheet) {
    attSheet = ss.insertSheet(SHEETS.ATTENDANCE);
    attSheet.appendRow(['recordId', 'email', 'date', 'checkIn', 'checkOut', 'status', 'remark', 'updatedAt']);
    attSheet.getRange('A1:H1').setFontWeight('bold').setBackground('#0f172a').setFontColor('#ffffff');
  }

  let cmsSheet = ss.getSheetByName(SHEETS.CMS);
  if (!cmsSheet) {
    cmsSheet = ss.insertSheet(SHEETS.CMS);
    cmsSheet.appendRow(['key', 'value']);
    cmsSheet.appendRow(['schoolName', 'SEKOLAH MENENGAH KEBANGSAAN JUGRA']);
    cmsSheet.appendRow(['schoolCode', 'BEA1066']);
    cmsSheet.appendRow(['officialTimeIn', '07:30']);
    cmsSheet.appendRow(['officialTimeOut', '14:30']);
    cmsSheet.appendRow(['officialTimeInPTG', '12:30']);
    cmsSheet.appendRow(['officialTimeOutPTG', '18:30']);
    cmsSheet.appendRow(['announcementTitle', 'Pemakluman Rekod Kehadiran Digital e-Hadir SMK Jugra']);
    cmsSheet.appendRow(['announcementBody', 'Semua guru sesi pagi (PG), sesi petang (PTG), PPKI dan AKP dimohon merekodkan kehadiran masuk dan pulang tepat pada waktunya.']);
    cmsSheet.appendRow(['announcementDate', '']);
    cmsSheet.appendRow(['qrToken', 'JUGRA-2026-A1']);
    cmsSheet.getRange('A1:B1').setFontWeight('bold').setBackground('#0f172a').setFontColor('#ffffff');
  }

  let logSheet = ss.getSheetByName(SHEETS.TELEMETRY);
  if (!logSheet) {
    logSheet = ss.insertSheet(SHEETS.TELEMETRY);
    logSheet.appendRow(['logId', 'timestamp', 'actorEmail', 'actorRole', 'category', 'eventName', 'outcome', 'details']);
    logSheet.getRange('A1:H1').setFontWeight('bold').setBackground('#0f172a').setFontColor('#ffffff');
  }

  return ss;
}

/**
 * Mengesahkan Google ID Token (JWT) terus dengan pelayan Google.
 * Mengelakkan pemalsuan identiti e-mel dari pihak klien.
 * Pilihan: tetapkan Script Property CLIENT_ID untuk semakan aud tambahan.
 */
function verifyGoogleToken(idToken) {
  if (!idToken) {
    throw new Error('Token pengesahan Google tiada.');
  }
  const url = 'https://oauth2.googleapis.com/tokeninfo?id_token=' + encodeURIComponent(idToken);
  const response = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
  const code = response.getResponseCode();

  if (code !== 200) {
    throw new Error('Token Google tidak sah atau telah tamat tempoh.');
  }

  const payload = JSON.parse(response.getContentText());
  if (!payload.email || payload.email_verified !== 'true') {
    throw new Error('Akaun Gmail belum disahkan oleh Google.');
  }

  const expectedClientId = PropertiesService.getScriptProperties().getProperty('CLIENT_ID');
  if (expectedClientId && payload.aud && payload.aud !== expectedClientId) {
    throw new Error('Token Google tidak dikeluarkan untuk aplikasi ini (aud mismatch).');
  }

  return {
    email: String(payload.email).toLowerCase().trim(),
    googleName: payload.name || '',
    picture: payload.picture || ''
  };
}

/**
 * Merekodkan setiap aktiviti, ralat & cubaan akses luar ke tab TelemetryLogs.
 */
function writeTelemetry(ss, actorEmail, actorRole, category, eventName, outcome, details) {
  const sheet = ss.getSheetByName(SHEETS.TELEMETRY);
  const logId = 'LOG-' + Date.now() + '-' + Math.floor(Math.random() * 1000);
  sheet.appendRow([
    logId,
    new Date().toISOString(),
    actorEmail || 'ANONYMOUS',
    actorRole || 'UNVERIFIED',
    category,
    eventName,
    outcome,
    details || ''
  ]);
}

/** Ujian kesihatan endpoint (GET). */
function doGet() {
  return ContentService
    .createTextOutput(JSON.stringify({ success: true, data: { status: 'OK', system: 'e-HADIR-SMK-JUGRA-BEA1066' } }))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Titik Masuk Utama Permintaan POST
 */
function doPost(e) {
  const lock = LockService.getScriptLock();
  const locked = lock.tryLock(10000);

  let ss = null;
  let verifiedGoogle = null;
  let registeredUser = null;
  let action = 'UNKNOWN';

  try {
    ss = initializeDatabase();
    const request = JSON.parse(e.postData.contents);
    action = request.action;
    const payload = request.payload || {};
    const clientMeta = request.clientMeta || {};

    // 1. Sahkan Identiti Gmail melalui Google Server
    verifiedGoogle = verifyGoogleToken(request.idToken);

    // 2. Semak pendaftaran Gmail dalam pangkalan data sekolah
    const userSheet = ss.getSheetByName(SHEETS.USERS);
    const userRows = userSheet.getDataRange().getValues();
    for (let i = 1; i < userRows.length; i++) {
      if (String(userRows[i][1]).toLowerCase().trim() === verifiedGoogle.email) {
        registeredUser = {
          id: userRows[i][0],
          email: userRows[i][1],
          name: userRows[i][2],
          role: userRows[i][3],
          position: userRows[i][4],
          category: userRows[i][6] || '',
          session: userRows[i][7] || '',
          ppki: userRows[i][8] === true || userRows[i][8] === 'TRUE',
          picture: verifiedGoogle.picture
        };
        break;
      }
    }

    // Jika Gmail tidak berdaftar -> Sekat & Rekod sebagai Cubaan Akses Luar (DENIED)
    if (!registeredUser) {
      writeTelemetry(
        ss,
        verifiedGoogle.email,
        'UNAUTHORIZED',
        'SECURITY_ALERT',
        'UNAUTHORIZED_GMAIL_ACCESS_ATTEMPT',
        'DENIED',
        'Cubaan akses menggunakan akaun luar (' + verifiedGoogle.googleName + '). Peranti: ' + (clientMeta.userAgent || '-')
      );
      throw new Error('Akses ditolak. Akaun ' + verifiedGoogle.email + ' tidak didaftarkan dalam sistem sekolah.');
    }

    let resultData = null;

    switch (action) {
      case 'VERIFY_GOOGLE_LOGIN':
        writeTelemetry(ss, registeredUser.email, registeredUser.role, 'AUTH', 'GMAIL_LOGIN_VERIFIED', 'SUCCESS', 'Log masuk berjaya (' + (clientMeta.timezone || '-') + ')');
        resultData = { user: registeredUser };
        break;

      case 'FETCH_WORKSPACE_DATA':
        resultData = handleFetchWorkspace(ss, registeredUser);
        break;

      case 'TEACHER_CHECK_IN':
        resultData = handleTeacherCheckIn(ss, registeredUser, payload.remark);
        break;

      case 'TEACHER_CHECK_OUT':
        resultData = handleTeacherCheckOut(ss, registeredUser, payload.remark);
        break;

      case 'TEACHER_SUBMIT_LEAVE':
        resultData = handleTeacherLeave(ss, registeredUser, payload);
        break;

      case 'ADMIN_SAVE_USER':
        enforceRole(registeredUser, ['admin', 'developer']);
        resultData = handleAdminSaveUser(ss, registeredUser, payload);
        break;

      case 'ADMIN_BULK_SAVE_USERS':
        enforceRole(registeredUser, ['admin', 'developer']);
        resultData = handleAdminBulkSaveUsers(ss, registeredUser, payload.users || []);
        break;

      case 'ADMIN_DELETE_USER':
        enforceRole(registeredUser, ['admin', 'developer']);
        resultData = handleAdminDeleteUser(ss, registeredUser, payload);
        break;

      case 'ADMIN_SET_ATTENDANCE':
        enforceRole(registeredUser, ['admin', 'developer']);
        resultData = handleAdminSetAttendance(ss, registeredUser, payload);
        break;

      case 'ADMIN_DELETE_ATTENDANCE':
        enforceRole(registeredUser, ['admin', 'developer']);
        resultData = handleAdminDeleteAttendance(ss, registeredUser, payload);
        break;

      case 'ADMIN_SAVE_CMS_CONFIG':
        enforceRole(registeredUser, ['admin']);
        resultData = handleAdminSaveCMS(ss, registeredUser, payload);
        break;

      case 'ADMIN_PUBLISH_ANNOUNCEMENT':
        enforceRole(registeredUser, ['admin']);
        resultData = handleAdminPublishAnnouncement(ss, registeredUser, payload);
        break;

      case 'RECORD_TELEMETRY':
        writeTelemetry(ss, registeredUser.email, registeredUser.role, payload.category, payload.eventName, payload.outcome, payload.details);
        resultData = { recorded: true };
        break;

      case 'FETCH_TELEMETRY':
        enforceRole(registeredUser, ['developer']);
        resultData = handleFetchTelemetry(ss);
        break;

      default:
        throw new Error('Operasi API tidak sah: ' + action);
    }

    return ContentService
      .createTextOutput(JSON.stringify({ success: true, data: resultData }))
      .setMimeType(ContentService.MimeType.JSON);

  } catch (err) {
    if (ss && registeredUser) {
      writeTelemetry(ss, registeredUser.email, registeredUser.role, 'SYSTEM_ERROR', 'ACTION_' + action + '_FAILED', 'ERROR', err.message);
    } else if (ss && verifiedGoogle) {
      writeTelemetry(ss, verifiedGoogle.email, 'UNAUTHORIZED', 'SYSTEM_ERROR', 'ACTION_' + action + '_FAILED', 'ERROR', err.message);
    }
    return ContentService
      .createTextOutput(JSON.stringify({ success: false, error: err.message }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    if (locked) lock.releaseLock();
  }
}

/**
 * Penguatkuasaan Kawalan Akses Peranan (RBAC)
 */
function enforceRole(user, allowedRoles) {
  if (!allowedRoles.includes(user.role)) {
    throw new Error('Pelanggaran polisi keselamatan: Peranan "' + user.role + '" tidak dibenarkan melaksanakan tindakan ini.');
  }
}

/** Paparan masa 12-jam AM/PM untuk mesej telemetri (data Attendance kekal HH:mm 24-jam). */
function formatTime12(hhmm) {
  if (!hhmm) return '-';
  const parts = String(hhmm).split(':');
  const h = parseInt(parts[0], 10) || 0;
  const suffix = h >= 12 ? 'PM' : 'AM';
  const h12 = h % 12 || 12;
  return String(h12).padStart(2, '0') + ':' + String(parts[1] || '00').padStart(2, '0') + ' ' + suffix;
}

/** Baca CMS_Config sebagai objek key->value. */
function readCMS(ss) {
  const cmsRows = ss.getSheetByName(SHEETS.CMS).getDataRange().getValues();
  const cms = {};
  cmsRows.slice(1).forEach(r => { if (r[0]) cms[r[0]] = r[1]; });
  return cms;
}

/** Waktu masuk rasmi mengikut sesi pengguna (PTG berasingan daripada PG). */
function officialTimeInFor(ss, user) {
  const cms = readCMS(ss);
  if (user && user.session === 'PTG') {
    return cms.officialTimeInPTG || '12:30';
  }
  return cms.officialTimeIn || '07:30';
}

/**
 * Pengambilan Data Terasing Mengikut Peranan:
 * - Guru hanya menerima rekod miliknya sendiri (Privasi Data).
 * - Admin & Developer menerima data keseluruhan.
 */
function handleFetchWorkspace(ss, user) {
  const cms = readCMS(ss);
  const tz = Session.getScriptTimeZone();

  const attRows = ss.getSheetByName(SHEETS.ATTENDANCE).getDataRange().getValues();
  let attendance = attRows.slice(1).map(r => ({
    recordId: r[0],
    email: r[1],
    date: r[2] instanceof Date ? Utilities.formatDate(r[2], tz, 'yyyy-MM-dd') : String(r[2]),
    checkIn: String(r[3] || ''),
    checkOut: String(r[4] || ''),
    status: r[5],
    remark: r[6] || ''
  }));

  if (user.role === 'teacher') {
    attendance = attendance.filter(a => String(a.email).toLowerCase() === String(user.email).toLowerCase());
    return { users: [], attendance, cms };
  }

  const userRows = ss.getSheetByName(SHEETS.USERS).getDataRange().getValues();
  const users = userRows.slice(1).map(r => ({
    id: r[0],
    email: r[1],
    name: r[2],
    role: r[3],
    position: r[4],
    category: r[6] || '',
    session: r[7] || '',
    ppki: r[8] === true || r[8] === 'TRUE'
  }));

  return { users, attendance, cms };
}

/**
 * Operasi Guru: Daftar Masuk (Check-In) — status ikut sesi (PG/AKP/PPKI vs PTG).
 */
function handleTeacherCheckIn(ss, user, remark) {
  const tz = Session.getScriptTimeZone();
  const now = new Date();
  const today = Utilities.formatDate(now, tz, 'yyyy-MM-dd');
  const currentTime = Utilities.formatDate(now, tz, 'HH:mm');

  const officialIn = officialTimeInFor(ss, user);
  const status = currentTime > officialIn ? 'Lewat' : 'Hadir';
  const sheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  const rows = sheet.getDataRange().getValues();

  for (let i = 1; i < rows.length; i++) {
    const rowDate = rows[i][2] instanceof Date ? Utilities.formatDate(rows[i][2], tz, 'yyyy-MM-dd') : String(rows[i][2]);
    if (String(rows[i][1]).toLowerCase() === String(user.email).toLowerCase() && rowDate === today) {
      throw new Error('Rekod kehadiran anda untuk hari ini sudah wujud.');
    }
  }

  const recordId = 'ATT-' + Date.now();
  sheet.appendRow([recordId, user.email, today, currentTime, '', status, remark || '', now.toISOString()]);
  writeTelemetry(ss, user.email, user.role, 'TEACHER_ACTION', 'CHECK_IN', 'SUCCESS', 'Masuk jam ' + formatTime12(currentTime) + ' (' + status + ')');
  return { recordId, status, checkIn: currentTime };
}

/**
 * Operasi Guru: Daftar Keluar (Check-Out)
 */
function handleTeacherCheckOut(ss, user, remark) {
  const tz = Session.getScriptTimeZone();
  const now = new Date();
  const today = Utilities.formatDate(now, tz, 'yyyy-MM-dd');
  const currentTime = Utilities.formatDate(now, tz, 'HH:mm');

  const sheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  const rows = sheet.getDataRange().getValues();

  for (let i = 1; i < rows.length; i++) {
    const rowDate = rows[i][2] instanceof Date ? Utilities.formatDate(rows[i][2], tz, 'yyyy-MM-dd') : String(rows[i][2]);
    if (String(rows[i][1]).toLowerCase() === String(user.email).toLowerCase() && rowDate === today) {
      if (rows[i][4]) throw new Error('Anda telah merekodkan daftar keluar hari ini.');
      const existingRemark = rows[i][6] ? String(rows[i][6]) : '';
      const updatedRemark = remark ? (existingRemark ? existingRemark + ' | Keluar: ' + remark : remark) : existingRemark;

      sheet.getRange(i + 1, 5).setValue(currentTime);
      sheet.getRange(i + 1, 7).setValue(updatedRemark);
      sheet.getRange(i + 1, 8).setValue(now.toISOString());

      writeTelemetry(ss, user.email, user.role, 'TEACHER_ACTION', 'CHECK_OUT', 'SUCCESS', 'Keluar jam ' + formatTime12(currentTime));
      return { checkOut: currentTime };
    }
  }
  throw new Error('Sila rekodkan daftar masuk terlebih dahulu.');
}

/**
 * Operasi Guru: Rekod Cuti / Urusan Rasmi
 */
function handleTeacherLeave(ss, user, payload) {
  const tz = Session.getScriptTimeZone();
  const sheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  const rows = sheet.getDataRange().getValues();

  for (let i = 1; i < rows.length; i++) {
    const rowDate = rows[i][2] instanceof Date ? Utilities.formatDate(rows[i][2], tz, 'yyyy-MM-dd') : String(rows[i][2]);
    if (String(rows[i][1]).toLowerCase() === String(user.email).toLowerCase() && rowDate === payload.date) {
      sheet.getRange(i + 1, 6, 1, 3).setValues([[payload.status, payload.remark, new Date().toISOString()]]);
      writeTelemetry(ss, user.email, user.role, 'TEACHER_ACTION', 'SUBMIT_LEAVE', 'SUCCESS', payload.date + ': ' + payload.status);
      return { updated: true };
    }
  }

  sheet.appendRow(['ATT-' + Date.now(), user.email, payload.date, '', '', payload.status, payload.remark, new Date().toISOString()]);
  writeTelemetry(ss, user.email, user.role, 'TEACHER_ACTION', 'SUBMIT_LEAVE', 'SUCCESS', payload.date + ': ' + payload.status);
  return { created: true };
}

/** Cari baris Users mengikut id ATAU email (pulang -1 jika tiada). */
function findUserRowIndex(rows, id, email) {
  const targetId = id ? String(id).toLowerCase().trim() : '';
  const targetEmail = email ? String(email).toLowerCase().trim() : '';
  for (let i = 1; i < rows.length; i++) {
    if (targetId && String(rows[i][0]).toLowerCase().trim() === targetId) return i;
    if (targetEmail && String(rows[i][1]).toLowerCase().trim() === targetEmail) return i;
  }
  return -1;
}

/**
 * Operasi Admin: Daftar / Kemas Kini Akaun Gmail (upsert mengikut id, kemudian email).
 */
function handleAdminSaveUser(ss, actor, payload) {
  const sheet = ss.getSheetByName(SHEETS.USERS);
  const rows = sheet.getDataRange().getValues();
  const targetEmail = String(payload.email || '').toLowerCase().trim();
  const idx = findUserRowIndex(rows, payload.id, targetEmail);

  if (idx >= 0) {
    sheet.getRange(idx + 1, 1, 1, 9).setValues([[
      rows[idx][0],
      targetEmail || rows[idx][1],
      payload.name || rows[idx][2],
      payload.role || rows[idx][3],
      payload.position || rows[idx][4],
      rows[idx][5] || new Date().toISOString(),
      payload.category || rows[idx][6] || '',
      payload.session || rows[idx][7] || '',
      payload.ppki === true || payload.ppki === 'TRUE' || rows[idx][8] === true
    ]]);
    writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'UPDATE_USER', 'SUCCESS', 'Kemas kini akaun ' + (targetEmail || String(rows[idx][0])) + ' (' + (payload.role || rows[idx][3]) + ')');
    return { updated: true, id: rows[idx][0] };
  }

  const prefix = payload.role === 'admin' ? 'ADM' : (payload.role === 'developer' ? 'DEV' : 'SMK');
  const roleCount = rows.slice(1).filter(r => r[3] === payload.role).length + 1;
  const newId = payload.id ? String(payload.id).toUpperCase().trim() : (prefix + '-' + String(roleCount).padStart(3, '0'));
  sheet.appendRow([
    newId,
    targetEmail,
    payload.name || '',
    payload.role || 'teacher',
    payload.position || '',
    new Date().toISOString(),
    payload.category || '',
    payload.session || '',
    payload.ppki === true || payload.ppki === 'TRUE'
  ]);
  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'REGISTER_USER', 'SUCCESS', 'Daftar akaun baharu ' + targetEmail + ' sebagai ' + (payload.role || 'teacher'));
  return { id: newId };
}

/** Import pukal pengguna (dipanggil oleh Import CSV Pukal dalam portal admin). */
function handleAdminBulkSaveUsers(ss, actor, users) {
  let saved = 0;
  (users || []).forEach(u => {
    if (!u || (!u.id && !u.email)) return;
    handleAdminSaveUser(ss, actor, u);
    saved++;
  });
  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'BULK_SAVE_USERS', 'SUCCESS', 'Import pukal ' + saved + ' rekod pengguna');
  return { saved };
}

/** Padam pengguna daripada direktori (mengikut id atau email). */
function handleAdminDeleteUser(ss, actor, payload) {
  const sheet = ss.getSheetByName(SHEETS.USERS);
  const rows = sheet.getDataRange().getValues();
  const idx = findUserRowIndex(rows, payload.id, payload.email || payload.targetEmail);
  if (idx < 0) throw new Error('Pengguna tidak ditemui untuk dipadamkan.');
  const removedId = rows[idx][0];
  sheet.deleteRow(idx + 1);
  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'DELETE_USER', 'SUCCESS', 'Padam pengguna ' + removedId);
  return { deleted: true, id: removedId };
}

/**
 * Operasi Admin: Tetapkan / kemas kini status kehadiran seseorang warga
 * untuk tarikh tertentu (butang UBAH). Payload: {staffId|email, date, status, remark, checkIn}
 */
function handleAdminSetAttendance(ss, actor, payload) {
  const tz = Session.getScriptTimeZone();
  const date = payload.date || Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd');

  // Kenal pasti email sasaran melalui tab Users (payload boleh beri staffId G001/A001)
  const userRows = ss.getSheetByName(SHEETS.USERS).getDataRange().getValues();
  const uIdx = findUserRowIndex(userRows, payload.staffId, payload.email);
  if (uIdx < 0) throw new Error('Warga sasaran tidak ditemui dalam direktori Users.');
  const targetEmail = String(userRows[uIdx][1]).toLowerCase().trim();
  if (!targetEmail) throw new Error('Warga ' + userRows[uIdx][0] + ' belum mempunyai Gmail berdaftar; status tidak boleh diselaraskan ke Sheets.');

  const sheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  const rows = sheet.getDataRange().getValues();
  for (let i = 1; i < rows.length; i++) {
    const rowDate = rows[i][2] instanceof Date ? Utilities.formatDate(rows[i][2], tz, 'yyyy-MM-dd') : String(rows[i][2]);
    if (String(rows[i][1]).toLowerCase() === targetEmail && rowDate === date) {
      sheet.getRange(i + 1, 6, 1, 3).setValues([[payload.status, payload.remark || '', new Date().toISOString()]]);
      if (payload.checkIn) sheet.getRange(i + 1, 4).setValue(payload.checkIn);
      if (payload.checkOut !== undefined) sheet.getRange(i + 1, 5).setValue(payload.checkOut);
      writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'SET_ATTENDANCE', 'SUCCESS', targetEmail + ' ' + date + ' -> ' + payload.status);
      return { updated: true };
    }
  }

  sheet.appendRow(['ATT-' + Date.now(), targetEmail, date, payload.checkIn || '', payload.checkOut || '', payload.status, payload.remark || '', new Date().toISOString()]);
  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'SET_ATTENDANCE', 'SUCCESS', targetEmail + ' ' + date + ' -> ' + payload.status + ' (baharu)');
  return { created: true };
}

/**
 * Operasi Admin: Padam rekod kehadiran yang tersalah direkodkan
 * (cth. tertekan di luar waktu sekolah). Payload: {staffId|email, date, remark}
 */
function handleAdminDeleteAttendance(ss, actor, payload) {
  const tz = Session.getScriptTimeZone();
  const date = payload.date || Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd');

  const userRows = ss.getSheetByName(SHEETS.USERS).getDataRange().getValues();
  const uIdx = findUserRowIndex(userRows, payload.staffId, payload.email);
  if (uIdx < 0) throw new Error('Warga sasaran tidak ditemui dalam direktori Users.');
  const targetEmail = String(userRows[uIdx][1]).toLowerCase().trim();
  if (!targetEmail) throw new Error('Warga ' + userRows[uIdx][0] + ' belum mempunyai Gmail berdaftar.');

  const sheet = ss.getSheetByName(SHEETS.ATTENDANCE);
  const rows = sheet.getDataRange().getValues();
  for (let i = 1; i < rows.length; i++) {
    const rowDate = rows[i][2] instanceof Date ? Utilities.formatDate(rows[i][2], tz, 'yyyy-MM-dd') : String(rows[i][2]);
    if (String(rows[i][1]).toLowerCase() === targetEmail && rowDate === date) {
      sheet.deleteRow(i + 1);
      writeTelemetry(ss, actor.email, actor.role, 'ADMIN_ACTION', 'DELETE_ATTENDANCE', 'SUCCESS', targetEmail + ' ' + date + ' dipadam — ' + (payload.remark || 'tiada sebab'));
      return { deleted: true };
    }
  }
  throw new Error('Rekod kehadiran sasaran tidak ditemui untuk dipadamkan.');
}

/**
 * Operasi Admin: Kemas Kini Konfigurasi CMS Sekolah
 */
function handleAdminSaveCMS(ss, actor, payload) {
  const sheet = ss.getSheetByName(SHEETS.CMS);
  const rows = sheet.getDataRange().getValues();
  const updates = {
    schoolName: payload.schoolName,
    schoolCode: payload.schoolCode,
    officialTimeIn: payload.officialTimeIn,
    officialTimeOut: payload.officialTimeOut,
    officialTimeInPTG: payload.officialTimeInPTG,
    officialTimeOutPTG: payload.officialTimeOutPTG,
    qrToken: payload.qrToken
  };

  const existingKeys = {};
  for (let i = 1; i < rows.length; i++) {
    const key = rows[i][0];
    existingKeys[key] = true;
    if (updates[key] !== undefined && updates[key] !== null && updates[key] !== '') {
      sheet.getRange(i + 1, 2).setValue(updates[key]);
    }
  }
  Object.keys(updates).forEach(key => {
    if (!existingKeys[key] && updates[key]) sheet.appendRow([key, updates[key]]);
  });

  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_CMS', 'UPDATE_SCHOOL_CONFIG', 'SUCCESS', payload.schoolName + ' (' + payload.schoolCode + ')');
  return { saved: true };
}

/**
 * Operasi Admin: Terbitkan Pengumuman Rasmi Sekolah ke Portal Guru
 */
function handleAdminPublishAnnouncement(ss, actor, payload) {
  const sheet = ss.getSheetByName(SHEETS.CMS);
  const rows = sheet.getDataRange().getValues();
  const todayStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'dd/MM/yyyy HH:mm');
  const updates = {
    announcementTitle: payload.announcementTitle,
    announcementBody: payload.announcementBody,
    announcementDate: todayStr
  };

  for (let i = 1; i < rows.length; i++) {
    const key = rows[i][0];
    if (updates.hasOwnProperty(key)) {
      sheet.getRange(i + 1, 2).setValue(updates[key]);
    }
  }

  writeTelemetry(ss, actor.email, actor.role, 'ADMIN_CMS', 'PUBLISH_ANNOUNCEMENT', 'SUCCESS', payload.announcementTitle);
  return { published: true };
}

/**
 * Operasi Developer: Tarik 250 Log Telemetri Terkini
 */
function handleFetchTelemetry(ss) {
  const sheet = ss.getSheetByName(SHEETS.TELEMETRY);
  const rows = sheet.getDataRange().getValues();
  if (rows.length <= 1) return [];

  return rows.slice(1).reverse().slice(0, 250).map(r => ({
    logId: r[0],
    timestamp: r[1],
    actorEmail: r[2],
    actorRole: r[3],
    category: r[4],
    eventName: r[5],
    outcome: r[6],
    details: r[7]
  }));
}
