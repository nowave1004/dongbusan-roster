/* ══════════════════════════════════════════════════════════════════════
   배치표참고용 · 회원/로그인/배치표 조회 (js/auth.js)

   두 가지 모드:
     1) 로컬 샘플 체험 모드 (config 의 SUPABASE_URL · SUPABASE_ANON_KEY 가 비어 있음)
        - 이 기기(localStorage)에만 가상 계정을 만든다. PIN 은 salt + SHA-256 해시로만 저장.
        - 배치표는 js/sample-data.js 의 SAMPLE_ROSTERS (가상 번호 101~105) 사용.
     2) Supabase 연결 모드 (config 두 값이 채워짐)
        - 아래 RPC 를 호출한다. PIN·팀코드 검증은 전부 서버(SQL, SECURITY DEFINER)에서 한다.
          · roster_register(p_caddy_no, p_pin, p_team_code)
          · roster_login(p_caddy_no, p_pin)
          · roster_get_days(p_caddy_no, p_pin)
        - 브라우저에는 PIN 해시도, 권한 없는 배치표 데이터도 내려오지 않는다.
   ══════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var CFG = window.ROSTER_CONFIG || {};
  var KEY_ACCOUNTS = 'dongbusan_roster_demo_accounts_v1';
  var KEY_SESSION = 'dongbusan_roster_session_v1';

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

  /* ───────────── 로컬 샘플 체험 모드 (localStorage 가상 계정) ───────────── */

  function randomSalt() {
    var a = new Uint8Array(16);
    if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(a);
    else for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256);
    var s = '';
    for (var j = 0; j < a.length; j++) s += ('0' + a[j].toString(16)).slice(-2);
    return s;
  }

  function hashPin(pin, salt) {
    return sha256Hex('dongbusan-roster-demo-v1|' + salt + '|' + pin);
  }

  function readAccounts() {
    try {
      var raw = window.localStorage.getItem(KEY_ACCOUNTS);
      var obj = raw ? JSON.parse(raw) : {};
      return (obj && typeof obj === 'object' && !Array.isArray(obj)) ? obj : {};
    } catch (e) { return {}; }
  }

  function writeAccounts(obj) {
    try { window.localStorage.setItem(KEY_ACCOUNTS, JSON.stringify(obj)); return true; }
    catch (e) { return false; }
  }

  function demoRegister(caddyNo, pin, teamCode) {
    if (!/^[0-9]{1,4}$/.test(caddyNo)) {
      return Promise.resolve({ ok: false, code: 'invalid_caddy_no', message: '캐디 번호는 숫자 1~4자리로 입력해 주세요.' });
    }
    if (!/^[0-9]{4,6}$/.test(pin)) {
      return Promise.resolve({ ok: false, code: 'invalid_pin', message: 'PIN은 숫자 4~6자리로 정해 주세요.' });
    }
    var acc = readAccounts();
    if (acc[caddyNo]) {
      return Promise.resolve({ ok: false, code: 'exists', message: '이미 등록된 번호예요. 로그인 탭에서 로그인해 주세요.' });
    }
    var min = Number(CFG.DEMO_CADDY_MIN || 101), max = Number(CFG.DEMO_CADDY_MAX || 105);
    var n = Number(caddyNo);
    if (!(n >= min && n <= max)) {
      return Promise.resolve({
        ok: false, code: 'demo_only',
        message: '샘플 체험 모드에서는 가상 번호 ' + min + '~' + max + '번만 등록할 수 있어요.'
      });
    }
    if (text(teamCode) !== text(CFG.DEMO_TEAM_CODE || 'DEMO')) {
      return Promise.resolve({ ok: false, code: 'bad_team_code', message: '팀 입장 코드가 맞지 않아요.' });
    }

    var salt = randomSalt();
    acc[caddyNo] = {
      salt: salt,
      hash: hashPin(pin, salt),
      role: 'member',
      createdAt: new Date().toISOString()
    };
    if (!writeAccounts(acc)) {
      return Promise.resolve({ ok: false, code: 'storage', message: '이 브라우저에 저장할 수 없어요. 시크릿 모드인지 확인해 주세요.' });
    }
    return Promise.resolve({ ok: true, caddy_no: caddyNo, role: 'member' });
  }

  function demoCheck(caddyNo, pin) {
    var acc = readAccounts();
    var rec = acc[caddyNo];
    if (!rec || !rec.salt || !rec.hash) {
      return { ok: false, code: 'not_found', message: "등록되지 않은 번호예요. '처음 등록' 탭에서 먼저 등록해 주세요." };
    }
    if (hashPin(pin, rec.salt) !== rec.hash) {
      return { ok: false, code: 'bad_pin', message: 'PIN이 맞지 않아요. 다시 한번 확인해 주세요.' };
    }
    return { ok: true, caddy_no: caddyNo, role: rec.role || 'member' };
  }

  function demoLogin(caddyNo, pin) {
    return Promise.resolve(demoCheck(caddyNo, pin));
  }

  function demoGetDays(caddyNo, pin) {
    var chk = demoCheck(caddyNo, pin);
    if (!chk.ok) return Promise.resolve(chk);
    var list = Array.isArray(window.SAMPLE_ROSTERS) ? window.SAMPLE_ROSTERS : [];
    return Promise.resolve({
      ok: true,
      caddy_no: caddyNo,
      role: chk.role,
      days: list.map(function (r) { return { date: r.date, data: r.data, sheet_url: r.sheet_url || '' }; })
    });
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

  function liveRegister(caddyNo, pin, teamCode) {
    return rpc('roster_register', { p_caddy_no: caddyNo, p_pin: pin, p_team_code: teamCode });
  }
  function liveLogin(caddyNo, pin) {
    return rpc('roster_login', { p_caddy_no: caddyNo, p_pin: pin });
  }
  function liveGetDays(caddyNo, pin) {
    return rpc('roster_get_days', { p_caddy_no: caddyNo, p_pin: pin });
  }

  /* ───────────── 로그인 세션 (탭을 닫으면 사라지는 sessionStorage) ───────────── */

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
    register: function (no, pin, team) { return isLive() ? liveRegister(no, pin, team) : demoRegister(no, pin, team); },
    login: function (no, pin) { return isLive() ? liveLogin(no, pin) : demoLogin(no, pin); },
    getDays: function (no, pin) { return isLive() ? liveGetDays(no, pin) : demoGetDays(no, pin); },
    demoHasAccount: function (no) { return !!readAccounts()[no]; },
    session: { get: sessionGet, set: sessionSet, clear: sessionClear },
    /* 테스트 확인용 (앱 로직에서는 쓰지 않음) */
    _sha256Hex: sha256Hex,
    _hashPin: hashPin
  };
})();
