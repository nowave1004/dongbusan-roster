/* ══════════════════════════════════════════════════════════════════════
   배치표참고용 · 입장 코드 · 마스터 관리창 (js/auth.js) — v2 초간단 2코드

   두 가지 모드:
     1) 로컬 샘플 체험 모드 (config 의 SUPABASE_URL · SUPABASE_ANON_KEY 가 비어 있음)
        - 이 기기(localStorage)에만 가상 코드 해시(salt + SHA-256)를 저장한다.
        - 기본 코드: 일반 'DEMO' · 마스터 'MASTER' (js/config.js 에서 바꿀 수 있음)
        - 배치표는 js/sample-data.js 의 SAMPLE_ROSTERS (가상 번호 101~105) 사용.
     2) Supabase 연결 모드 (config 두 값이 채워짐)
        - 아래 RPC 를 호출한다. 코드 검증은 전부 서버(SQL, SECURITY DEFINER)에서 한다.
          · roster_enter_with_code(p_code)                → { ok, role:'member'|'master', days }
          · roster_master_verify(p_master_code)           → { ok }
          · roster_master_update_codes(p_master_code, p_new_team_code, p_new_master_code)
        - 서버에 v2 SQL(dongbusan-roster-v2-codes.sql)이 아직 없으면 PostgREST 가
          HTTP 404 + code 'PGRST202' 를 돌려준다 → { ok:false, code:'pgrst202', message:'...대기 중...' }
   ══════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var CFG = window.ROSTER_CONFIG || {};
  var KEY_DEMO_CODES = 'dongbusan_roster_demo_codes_v2';
  var KEY_SESSION = 'dongbusan_roster_session_v2';
  var PGRST202_MSG = '서버 코드 기능 업데이트 대기 중입니다. 관리자가 SQL 설정을 마치면 바로 이용할 수 있어요.';

  function text(v) { return (v === undefined || v === null) ? '' : String(v).trim(); }

  function isLive() {
    return !!(text(CFG.SUPABASE_URL) && text(CFG.SUPABASE_ANON_KEY));
  }

  /* ───────────── SHA-256 (외부 라이브러리 없이, file:// 에서도 동작) ───────────── */

  function toUtf8Bytes(str) {
    if (typeof TextEncoder !== 'undefined') {
      return Array.prototype.slice.call(new TextEncoder().encode(str));
    }
    var s = unescape(encodeURIComponent(str)), out = [];
    for (var i = 0; i < s.length; i++) out.push(s.charCodeAt(i));
    return out;
  }

  function rotr(x, n) { return (x >>> n) | (x << (32 - n)); }

  function sha256Hex(input) {
    var K = [
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
    ];
    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];

    var bytes = toUtf8Bytes(String(input));
    var bitLen = bytes.length * 8;
    bytes.push(0x80);
    while (bytes.length % 64 !== 56) bytes.push(0);
    var hi = Math.floor(bitLen / 4294967296), lo = bitLen >>> 0;
    bytes.push((hi >>> 24) & 255, (hi >>> 16) & 255, (hi >>> 8) & 255, hi & 255);
    bytes.push((lo >>> 24) & 255, (lo >>> 16) & 255, (lo >>> 8) & 255, lo & 255);

    var w = new Array(64);
    for (var off = 0; off < bytes.length; off += 64) {
      var t;
      for (t = 0; t < 16; t++) {
        w[t] = ((bytes[off + t * 4] << 24) | (bytes[off + t * 4 + 1] << 16) | (bytes[off + t * 4 + 2] << 8) | bytes[off + t * 4 + 3]) | 0;
      }
      for (t = 16; t < 64; t++) {
        var x = w[t - 15], y = w[t - 2];
        var s0 = rotr(x, 7) ^ rotr(x, 18) ^ (x >>> 3);
        var s1 = rotr(y, 17) ^ rotr(y, 19) ^ (y >>> 10);
        w[t] = (w[t - 16] + s0 + w[t - 7] + s1) | 0;
      }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (t = 0; t < 64; t++) {
        var S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        var ch = (e & f) ^ (~e & g);
        var temp1 = (h + S1 + ch + K[t] + w[t]) | 0;
        var S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        var maj = (a & b) ^ (a & c) ^ (b & c);
        var temp2 = (S0 + maj) | 0;
        h = g; g = f; f = e; e = (d + temp1) | 0;
        d = c; c = b; b = a; a = (temp1 + temp2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }

    var out = '';
    for (var j = 0; j < 8; j++) out += ('00000000' + (H[j] >>> 0).toString(16)).slice(-8);
    return out;
  }

  /* ───────────── 로컬 샘플 체험 모드 (localStorage 가상 코드 해시) ───────────── */

  function randomSalt() {
    var a = new Uint8Array(16);
    if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(a);
    else for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256);
    var s = '';
    for (var j = 0; j < a.length; j++) s += ('0' + a[j].toString(16)).slice(-2);
    return s;
  }

  function hashCode(code, salt) {
    return sha256Hex('dongbusan-roster-demo-v2|' + salt + '|' + code);
  }

  function makeCodeRec(code) {
    var salt = randomSalt();
    return { salt: salt, hash: hashCode(code, salt) };
  }

  function readDemoCodes() {
    try {
      var raw = window.localStorage.getItem(KEY_DEMO_CODES);
      var obj = raw ? JSON.parse(raw) : null;
      if (obj && typeof obj === 'object' && (obj.team || obj.master)) return obj;
    } catch (e) {}
    return null;
  }

  /* 저장된 데모 코드가 없으면 config 의 기본 코드(DEMO · MASTER)로 한 번만 만들어 둔다 */
  function ensureDemoCodes() {
    var cur = readDemoCodes();
    if (cur) return cur;
    var teamCode = text(CFG.DEMO_TEAM_CODE || 'DEMO');
    var masterCode = text(CFG.DEMO_MASTER_CODE || 'MASTER');
    var out = {
      team: teamCode ? makeCodeRec(teamCode) : null,
      master: masterCode ? makeCodeRec(masterCode) : null
    };
    try { window.localStorage.setItem(KEY_DEMO_CODES, JSON.stringify(out)); } catch (e) {}
    return out;
  }

  function writeDemoCodes(obj) {
    try { window.localStorage.setItem(KEY_DEMO_CODES, JSON.stringify(obj)); return true; }
    catch (e) { return false; }
  }

  function demoHas(rec, code) {
    return !!(rec && rec.salt && rec.hash && code && hashCode(code, rec.salt) === rec.hash);
  }

  function demoDays() {
    var list = Array.isArray(window.SAMPLE_ROSTERS) ? window.SAMPLE_ROSTERS : [];
    return list.map(function (r) { return { date: r.date, data: r.data, sheet_url: r.sheet_url || '' }; });
  }

  function demoEnterWithCode(rawCode) {
    var code = text(rawCode);
    var db = ensureDemoCodes();
    var team = db ? db.team : null, master = db ? db.master : null;
    if (!team && !master) {
      return Promise.resolve({ ok: false, code: 'not_configured', message: '입장 코드가 아직 설정되지 않았어요. 관리자에게 문의해 주세요.' });
    }
    if (!code) {
      return Promise.resolve({ ok: false, code: 'bad_code', message: '입장 코드가 맞지 않아요.' });
    }
    if (team && demoHas(team, code)) {
      return Promise.resolve({ ok: true, role: 'member', days: demoDays() });
    }
    if (master && demoHas(master, code)) {
      return Promise.resolve({ ok: true, role: 'master', days: demoDays() });
    }
    return Promise.resolve({ ok: false, code: 'bad_code', message: '입장 코드가 맞지 않아요.' });
  }

  function demoMasterVerify(rawCode) {
    var code = text(rawCode);
    var db = ensureDemoCodes();
    var master = db ? db.master : null;
    if (!master) {
      return Promise.resolve({ ok: false, code: 'master_not_configured', message: '마스터 코드가 아직 설정되지 않았어요.' });
    }
    if (!code || !demoHas(master, code)) {
      return Promise.resolve({ ok: false, code: 'bad_master_code', message: '마스터 코드가 맞지 않아요.' });
    }
    return Promise.resolve({ ok: true });
  }

  function demoMasterUpdateCodes(rawMaster, rawTeamNew, rawMasterNew) {
    var masterIn = text(rawMaster);
    var teamNew = text(rawTeamNew);
    var masterNew = text(rawMasterNew);
    var db = ensureDemoCodes();
    var master = db ? db.master : null;
    if (!master) {
      return Promise.resolve({ ok: false, code: 'master_not_configured', message: '마스터 코드가 아직 설정되지 않았어요.' });
    }
    if (!masterIn || !demoHas(master, masterIn)) {
      return Promise.resolve({ ok: false, code: 'bad_master_code', message: '마스터 코드가 맞지 않아요.' });
    }
    if (!teamNew && !masterNew) {
      return Promise.resolve({ ok: false, code: 'no_new_code', message: '변경할 새 입장 코드를 입력해 주세요.' });
    }
    if (teamNew && (teamNew.length < 4 || teamNew.length > 32)) {
      return Promise.resolve({ ok: false, code: 'invalid_team_code', message: '일반 입장 코드는 4~32자로 입력해 주세요.' });
    }
    if (masterNew && (masterNew.length < 4 || masterNew.length > 32)) {
      return Promise.resolve({ ok: false, code: 'invalid_master_code', message: '마스터 입장 코드는 4~32자로 입력해 주세요.' });
    }
    if (teamNew && masterNew && teamNew === masterNew) {
      return Promise.resolve({ ok: false, code: 'same_code', message: '일반 입장 코드와 마스터 입장 코드는 서로 다르게 정해 주세요.' });
    }
    if (teamNew && !masterNew && demoHas(master, teamNew)) {
      return Promise.resolve({ ok: false, code: 'same_code', message: '일반 입장 코드는 마스터 입장 코드와 다르게 정해 주세요.' });
    }
    if (masterNew && !teamNew && demoHas(db.team, masterNew)) {
      return Promise.resolve({ ok: false, code: 'same_code', message: '마스터 입장 코드는 일반 입장 코드와 다르게 정해 주세요.' });
    }

    var next = { team: db.team, master: db.master };
    if (teamNew) next.team = makeCodeRec(teamNew);
    if (masterNew) next.master = makeCodeRec(masterNew);
    if (!writeDemoCodes(next)) {
      return Promise.resolve({ ok: false, code: 'storage', message: '이 브라우저에 저장할 수 없어요. 시크릿 모드인지 확인해 주세요.' });
    }

    var message;
    if (teamNew && masterNew) message = '일반 입장 코드와 마스터 입장 코드를 변경했어요.';
    else if (teamNew) message = '일반 입장 코드를 변경했어요. 기존 코드는 이제 무효예요.';
    else message = '마스터 입장 코드를 변경했어요. 기존 마스터 코드는 이제 무효예요.';

    return Promise.resolve({ ok: true, updated_team: !!teamNew, updated_master: !!masterNew, message: message });
  }

  /* ───────────── Supabase 연결 모드 (PostgREST RPC) ───────────── */

  function rpc(name, payload) {
    var base = text(CFG.SUPABASE_URL).replace(/\/+$/, '');
    var key = text(CFG.SUPABASE_ANON_KEY);
    return fetch(base + '/rest/v1/rpc/' + name, {
      method: 'POST',
      headers: {
        'apikey': key,
        'Authorization': 'Bearer ' + key,
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify(payload || {})
    }).then(function (res) {
      return res.text().then(function (txt) {
        var data = null;
        try { data = txt ? JSON.parse(txt) : null; } catch (e) { data = null; }
        if (!res.ok) {
          var errCode = (data && typeof data === 'object') ? text(data.code) : '';
          var errMsg = (data && typeof data === 'object') ? text(data.message) : '';
          /* v2 SQL 을 아직 실행하지 않은 서버: PostgREST 가 PGRST202(함수 없음) 로 답한다 */
          if (errCode === 'PGRST202' || errCode === 'PGRST203' ||
              /could not find the function/i.test(errMsg) || /schema cache/i.test(errMsg)) {
            return { ok: false, code: 'pgrst202', message: PGRST202_MSG };
          }
          if (window.console && console.warn) console.warn('[roster rpc] ' + name + ' HTTP ' + res.status + ' ' + String(txt || '').slice(0, 300));
          return { ok: false, code: 'http_' + res.status, message: '연결에 실패했어요. 잠시 후 다시 시도해 주세요.' };
        }
        if (!data || typeof data !== 'object') {
          return { ok: false, code: 'bad_response', message: '응답을 읽지 못했어요. 잠시 후 다시 시도해 주세요.' };
        }
        return data;
      });
    });
  }

  function liveEnterWithCode(code) {
    return rpc('roster_enter_with_code', { p_code: code });
  }

  function liveMasterVerify(masterCode) {
    return rpc('roster_master_verify', { p_master_code: masterCode });
  }

  function liveMasterUpdateCodes(masterCode, newTeamCode, newMasterCode) {
    /* 세 키를 항상 보내 PostgREST 가 함수를 정확히 찾게 한다 (변경 안 하는 값은 null) */
    return rpc('roster_master_update_codes', {
      p_master_code: masterCode,
      p_new_team_code: newTeamCode ? newTeamCode : null,
      p_new_master_code: newMasterCode ? newMasterCode : null
    });
  }

  /* ───────────── 입장 세션 (탭을 닫으면 사라지는 sessionStorage · localStorage 에는 절대 남기지 않음) ───────────── */

  function sessionGet() {
    try {
      var raw = window.sessionStorage.getItem(KEY_SESSION);
      var obj = raw ? JSON.parse(raw) : null;
      return (obj && typeof obj === 'object') ? obj : null;
    } catch (e) { return null; }
  }
  function sessionSet(obj) {
    try { window.sessionStorage.setItem(KEY_SESSION, JSON.stringify(obj || {})); return true; }
    catch (e) { return false; }
  }
  function sessionClear() {
    try { window.sessionStorage.removeItem(KEY_SESSION); } catch (e) {}
  }

  window.RosterAuth = {
    isLive: isLive,
    enterWithCode: function (code) { return isLive() ? liveEnterWithCode(code) : demoEnterWithCode(code); },
    masterVerify: function (code) { return isLive() ? liveMasterVerify(code) : demoMasterVerify(code); },
    masterUpdateCodes: function (masterCode, newTeamCode, newMasterCode) {
      return isLive()
        ? liveMasterUpdateCodes(masterCode, newTeamCode, newMasterCode)
        : demoMasterUpdateCodes(masterCode, newTeamCode, newMasterCode);
    },
    session: { get: sessionGet, set: sessionSet, clear: sessionClear },
    /* 테스트 확인용 (앱 로직에서는 쓰지 않음) */
    _sha256Hex: sha256Hex,
    _hashCode: hashCode,
    _KEY_DEMO_CODES: KEY_DEMO_CODES,
    _KEY_SESSION: KEY_SESSION
  };
})();
