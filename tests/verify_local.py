# -*- coding: utf-8 -*-
"""배치표참고용 웹 시제품 · 로컬 샘플 체험 모드 검증 (Playwright · 360x800 모바일)
- 게이트(로그인/처음 등록) 표시 · 처음 등록(101 / 1234 / DEMO) → 배치표 열림 · 101 강조
- 로그아웃 → 틀린 PIN 거절 → 맞는 PIN 로그인 → 새로고침 유지
- 날짜 칩 · 검색(다른 캐디 보기/해제) · 기상 시간 저장 · 나루TR 푸터 링크
- 콘솔 오류 0건 · 가로 넘침 0건 · 스크린샷 2장 저장
"""
import functools, http.server, threading, json, hashlib, os, sys, re, shutil
from playwright.sync_api import sync_playwright

SRC = '/workspace/work/dongbusan-roster'
DL = '/workspace/downloads'
TMP = '/workspace/tmp/dongbusan-build'
os.makedirs(TMP, exist_ok=True)
# 로컬 샘플 체험 모드 검증: 실제 config.js 가 실서비스 키로 채워져 있어도,
# 임시 복사본에서 키를 비워 '로컬 샘플 체험 모드'로만 돌린다 (실제 Supabase 호출 0건).
SITE = os.path.join(TMP, 'local-site')
if os.path.exists(SITE):
    shutil.rmtree(SITE)
shutil.copytree(SRC, SITE, ignore=shutil.ignore_patterns('tests', 'README.md', '.git'))
with open(os.path.join(SITE, 'js', 'config.js'), 'r', encoding='utf-8') as f:
    cfg = f.read()
cfg2 = re.sub(r"SUPABASE_URL:\s*'[^']*'", "SUPABASE_URL: ''", cfg)
cfg2 = re.sub(r"SUPABASE_ANON_KEY:\s*'[^']*'", "SUPABASE_ANON_KEY: ''", cfg2)
assert "SUPABASE_URL: ''" in cfg2 and "SUPABASE_ANON_KEY: ''" in cfg2
with open(os.path.join(SITE, 'js', 'config.js'), 'w', encoding='utf-8') as f:
    f.write(cfg2)

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def do_GET(self):
        if self.path == '/favicon.ico':
            self.send_response(204); self.end_headers(); return
        super().do_GET()

class Quiet(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    def log_message(self, *a):
        pass

httpd = Quiet(('127.0.0.1', 0), functools.partial(Handler, directory=SITE))
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % port

results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond)))
    line = ('PASS ' if cond else 'FAIL ') + name
    if detail != '':
        line += '  [' + str(detail) + ']'
    print(line, flush=True)

def overflow_info(page):
    return page.evaluate("""() => {
      const de = document.documentElement;
      const vw = window.innerWidth;
      let maxR = 0, worst = '';
      for (const el of document.querySelectorAll('body *')) {
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        const r = el.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) continue;
        if (r.right > maxR) { maxR = r.right; worst = el.tagName + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className : ''); }
      }
      return { vw, docSW: de.scrollWidth, bodySW: document.body.scrollWidth, maxR: Math.round(maxR * 10) / 10, worst };
    }""")

def no_overflow(page, label):
    info = overflow_info(page)
    ok = info['docSW'] <= info['vw'] and info['bodySW'] <= info['vw']
    check('가로 넘침 없음 · ' + label, ok, 'vw=%s docSW=%s bodySW=%s maxR=%s worst=%s' % (info['vw'], info['docSW'], info['bodySW'], info['maxR'], info['worst']))
    return info

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    console_errors = []
    page_errors = []
    failed_reqs = []
    page.on('console', lambda m: console_errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append('pageerror: ' + str(e)))
    page.on('requestfailed', lambda r: failed_reqs.append(r.url + ' :: ' + str(r.failure)))

    # ── A. 게이트 화면 ────────────────────────────────────────────────
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(300)
    check('게이트 화면 표시', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('로그인 탭 기본 선택', page.get_attribute('#gate-tab-login', 'aria-selected') == 'true' and page.is_visible('#gate-form-login') and page.is_hidden('#gate-form-register'))
    check('탭 이름', page.inner_text('#gate-tab-login') == '로그인' and page.inner_text('#gate-tab-register') == '처음 등록')
    check('게이트 샘플 배지', page.is_visible('#gate-demo-badge') and page.inner_text('#gate-demo-badge').strip() == '샘플 체험 데이터 · 실제 이름 0건', page.inner_text('#gate-demo-badge'))
    no_overflow(page, '게이트(로그인)')
    page.screenshot(path=os.path.join(DL, 'dongbusan-login-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-login-360.png'))

    # 등록 탭 모습 확인용(작업 폴더)
    page.click('#gate-tab-register')
    page.wait_for_timeout(150)
    check('처음 등록 탭 전환', page.is_visible('#gate-form-register') and page.is_hidden('#gate-form-login'))
    check('팀 입장 코드 DEMO 안내', 'DEMO' in page.inner_text('#reg-hint'), page.inner_text('#reg-hint'))
    no_overflow(page, '게이트(처음 등록)')
    page.screenshot(path=os.path.join(TMP, 'shot-gate-register.png'))

    # ── B. 처음 등록 101 + 1234 + DEMO ────────────────────────────────
    page.fill('#reg-no', '101')
    page.fill('#reg-pin', '1234')
    page.fill('#reg-team', 'DEMO')
    page.click('#register-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)

    check('등록 → 배치표 화면 열림', page.is_visible('#screen-roster') and page.is_hidden('#screen-gate'))
    check('헤더 내 번호 = 101번', page.inner_text('#acct-no').strip() == '내 번호 101번', page.inner_text('#acct-no'))
    check('배치표 화면 샘플 배지', page.is_visible('#roster-demo-badge') and page.inner_text('#roster-demo-badge').strip() == '샘플 체험 데이터 · 실제 이름 0건')
    check('기본 날짜 = 12/24 (목)', page.inner_text('#hero-date').strip() == '12/24 (목)', page.inner_text('#hero-date'))
    check('히어로: 내 자리', page.inner_text('#hero-who').strip() == '내 자리', page.inner_text('#hero-who'))
    check('히어로: 티오프 07:12', page.inner_text('#hero-tee').strip() == '07:12', page.inner_text('#hero-tee'))
    check('히어로: 코스 Hill', page.inner_text('#hero-course').strip() == 'Hill', page.inner_text('#hero-course'))
    check('히어로: 기상 04:12 (3시간 전)', page.inner_text('#hero-wake').strip() == '04:12', page.inner_text('#hero-wake'))
    rest = page.inner_text('#hero-rest').strip()
    check('히어로: 1번째 · 카트 1번', ('1번째' in rest and '카트 1번' in rest), rest)
    badge_txt = page.inner_text('#hero-badge-text').strip()
    check('히어로: 101 샘플A · 카트 1번', badge_txt == '101 샘플A · 카트 1번', badge_txt)

    chips = page.eval_on_selector_all('#chips .chip', 'els => els.map(e => e.textContent.trim())')
    check('날짜 칩 3일 (12/24·12/23·12/22)', chips == ['12/24 (목)', '12/23 (수)', '12/22 (화)'], chips)
    check('선택된 날짜 칩', page.inner_text('#chips .chip.on').strip() == '12/24 (목)')

    h1 = page.eval_on_selector_all('#sheet1 .sh-head > *', 'els => els.map(e => e.textContent.trim())')
    check('1부 시간표 머리글 시간|Hill|Lake|Valley', h1 == ['시간', 'Hill', 'Lake', 'Valley'], h1)
    check('1부 시간표 10행', page.locator('#sheet1 .sh-row').count() == 11, page.locator('#sheet1 .sh-row').count())
    check('2부 시간표 20행', page.locator('#sheet2 .sh-row').count() == 21, page.locator('#sheet2 .sh-row').count())
    row0 = page.eval_on_selector_all('#sheet1 .sh-row:nth-child(2) .sh-c', 'els => els.map(e => e.innerText.replace(/\\s+/g, " ").trim())')
    check('1부 첫 줄(07:12) = 101 샘플A / 103 샘플C / 102 샘플B',
          (len(row0) == 3 and '샘플A' in row0[0] and '샘플C' in row0[1] and '샘플B' in row0[2]), row0)
    me_cells = page.locator('.sh-c.me').count()
    check('101번 자리 강조(me) 5칸 (12/24)', me_cells == 5, me_cells)
    check('me 강조 칸이 101번', page.locator('.sh-c.me button[data-no="101"]').count() == me_cells)
    check('me 칸에 카트 표시', '카트 1' in page.locator('.sh-c.me').first.inner_text(), page.locator('.sh-c.me').first.inner_text().replace('\n', ' '))
    check('본문 표시 · 빈 화면 숨김', page.is_visible('#main') and page.is_hidden('#empty-wrap'))
    check('기상 시간 선택값 기본 180', page.input_value('#wake-offset') == '180', page.input_value('#wake-offset'))
    no_overflow(page, '배치표(로그인 직후)')

    page.screenshot(path=os.path.join(DL, 'dongbusan-roster-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-roster-360.png'))
    page.screenshot(path=os.path.join(TMP, 'shot-roster-full.png'), full_page=True)

    # ── C. 나루TR 푸터 링크 ──────────────────────────────────────────
    a = page.locator('.naurutr-foot a')
    check('나루TR 푸터 링크 존재', a.count() == 1)
    check('푸터 링크 주소', a.get_attribute('href') == 'https://narouter.kr/portfolio/', a.get_attribute('href'))
    check('푸터 링크 새 창 + noopener', a.get_attribute('target') == '_blank' and a.get_attribute('rel') == 'noopener')
    check('푸터 링크 문구', '우리 동네 알짜 정보 · 나·루터(나루TR)' in a.inner_text(), a.inner_text())
    a.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    check('푸터 링크 보임', a.is_visible())
    page.screenshot(path=os.path.join(TMP, 'shot-roster-bottom.png'))
    try:
        with ctx.expect_page(timeout=8000) as pinfo:
            a.click()
        popup = pinfo.value
        try:
            popup.wait_for_load_state('domcontentloaded', timeout=15000)
        except Exception as e:
            print('  (popup load note:', str(e)[:120], ')')
        check('푸터 링크 클릭 → narouter.kr/portfolio/ 새 창', popup.url.startswith('https://narouter.kr/portfolio/'), popup.url)
        popup.close()
    except Exception as e:
        check('푸터 링크 클릭 → narouter.kr/portfolio/ 새 창', False, repr(e)[:200])

    # ── D. 로그아웃 → 틀린 PIN → 맞는 PIN → 새로고침 유지 ────────────
    page.evaluate("window.scrollTo(0,0)")
    page.click('#logout-btn')
    page.wait_for_timeout(200)
    check('로그아웃 → 게이트로 복귀', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('로그아웃 후 입력칸 비움', page.input_value('#login-no') == '' and page.input_value('#login-pin') == '')
    sess = page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v1')")
    check('로그아웃 후 세션 삭제', sess is None, sess)
    check('로그아웃 후 내 번호 저장 삭제', page.evaluate("localStorage.getItem('dongbusan_my_caddy_num')") is None)

    page.fill('#login-no', '101')
    page.fill('#login-pin', '9999')
    page.click('#login-submit')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    msg = page.inner_text('#gate-msg').strip()
    check('틀린 PIN 거절 메시지', 'PIN이 맞지 않아요' in msg, msg)
    check('틀린 PIN → 여전히 게이트', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))

    page.fill('#login-pin', '1234')
    page.click('#login-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(250)
    check('맞는 PIN → 다시 로그인', page.is_visible('#screen-roster') and page.inner_text('#acct-no').strip() == '내 번호 101번')
    check('다시 로그인 후 히어로 07:12 Hill', page.inner_text('#hero-tee').strip() == '07:12' and page.inner_text('#hero-course').strip() == 'Hill')

    page.reload(wait_until='networkidle')
    page.wait_for_timeout(400)
    check('새로고침 → 로그인 유지', page.is_visible('#screen-roster') and page.inner_text('#acct-no').strip() == '내 번호 101번')

    # ── E. 날짜 칩 · 검색 · 기상 시간 ────────────────────────────────
    def click_chip(label):
        page.locator('#chips .chip', has_text=label).first.click()
        page.wait_for_timeout(200)

    click_chip('12/23 (수)')
    check('12/23 → 101 강조 6칸', page.locator('.sh-c.me button[data-no="101"]').count() == 6, page.locator('.sh-c.me').count())
    check('12/23 히어로 = 07:12 Lake', page.inner_text('#hero-tee').strip() == '07:12' and page.inner_text('#hero-course').strip() == 'Lake', page.inner_text('#hero-tee') + ' ' + page.inner_text('#hero-course'))
    click_chip('12/22 (화)')
    check('12/22 → 101 강조 5칸', page.locator('.sh-c.me button[data-no="101"]').count() == 5, page.locator('.sh-c.me').count())

    page.fill('#search-input', '샘플C')
    page.wait_for_timeout(200)
    hits_all = page.eval_on_selector_all('#search-hits .hit', 'els => els.map(e => e.innerText.replace(/\\s+/g, " ").trim())')
    check('이름 검색 결과 표시 (103 샘플C 배치 5건)', page.is_visible('#search-hits') and len(hits_all) == 5 and all(('103' in h and '샘플C' in h) for h in hits_all), hits_all[:2])
    hit_txt = hits_all[0] if hits_all else ''
    check('첫 검색 결과 = 103 샘플C · 3번째 · 07:12 Valley', ('103 샘플C' in hit_txt and '3번째' in hit_txt and '07:12 Valley' in hit_txt), hit_txt)
    page.click('#search-hits .hit')
    page.wait_for_timeout(200)
    check('검색 결과 클릭 → 선택한 캐디로 전환', page.inner_text('#hero-who').strip() == '선택한 캐디' and page.inner_text('#hero-tee').strip() == '07:12' and page.inner_text('#hero-course').strip() == 'Valley',
          page.inner_text('#hero-who') + ' / ' + page.inner_text('#hero-tee') + ' ' + page.inner_text('#hero-course'))
    check('다른 캐디 조회 중에도 내 번호(101) 강조 유지', page.locator('.sh-c.me button[data-no="101"]').count() == 5)
    check('조회 중인 103 칸 표시(view) 5칸', page.locator('.sh-c.view button[data-no="103"]').count() == 5, page.locator('.sh-c.view').count())
    no_overflow(page, '다른 캐디 조회')
    page.click('#clear-btn')
    page.wait_for_timeout(200)
    check('해제 → 내 자리(101)로 복귀', page.inner_text('#hero-who').strip() == '내 자리' and page.inner_text('#hero-badge-text').strip() == '101 샘플A · 카트 1번' and page.locator('.sh-c.view').count() == 0)

    page.select_option('#wake-offset', '60')
    page.wait_for_timeout(200)
    check('기상 시간 1시간 전 → 06:12', page.inner_text('#hero-wake').strip() == '06:12', page.inner_text('#hero-wake'))
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(400)
    check('새로고침 → 기상 시간 설정 유지(60분)', page.input_value('#wake-offset') == '60' and page.inner_text('#hero-wake').strip() == '06:12',
          page.input_value('#wake-offset') + ' / ' + page.inner_text('#hero-wake'))
    check('새로고침 후에도 내 번호 101번', page.inner_text('#acct-no').strip() == '내 번호 101번')
    page.select_option('#wake-offset', '180')
    page.wait_for_timeout(150)

    # ── F. 등록 검증 메시지 · 다른 번호(102) 등록 ────────────────────
    page.click('#logout-btn')
    page.wait_for_timeout(200)
    page.click('#gate-tab-register')
    page.fill('#reg-no', '101'); page.fill('#reg-pin', '1234'); page.fill('#reg-team', 'DEMO')
    page.click('#register-submit')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    msg = page.inner_text('#gate-msg').strip()
    check('이미 등록된 번호 거절', '이미 등록된 번호' in msg, msg)

    page.fill('#reg-no', '999'); page.fill('#reg-pin', '1234'); page.fill('#reg-team', 'DEMO')
    page.click('#register-submit')
    page.wait_for_timeout(250)
    msg = page.inner_text('#gate-msg').strip()
    check('샘플 모드 번호 범위(101~105) 안내', '101~105' in msg, msg)

    page.fill('#reg-no', '102'); page.fill('#reg-team', 'WRONG')
    page.click('#register-submit')
    page.wait_for_timeout(250)
    msg = page.inner_text('#gate-msg').strip()
    check('틀린 팀 입장 코드 거절', '팀 입장 코드가 맞지 않아요' in msg, msg)

    page.fill('#reg-team', 'DEMO')
    page.fill('#reg-pin', '5678')
    page.click('#register-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(250)
    check('102 등록 → 내 번호 102번', page.inner_text('#acct-no').strip() == '내 번호 102번')
    check('102 히어로 = 07:12 Valley', page.inner_text('#hero-tee').strip() == '07:12' and page.inner_text('#hero-course').strip() == 'Valley', page.inner_text('#hero-tee') + ' ' + page.inner_text('#hero-course'))
    check('102 강조 6칸 (12/24)', page.locator('.sh-c.me button[data-no="102"]').count() == 6, page.locator('.sh-c.me').count())

    # ── G. 저장된 계정에 평문 PIN 이 없는지 + 해시 확인 ─────────────
    raw = page.evaluate("localStorage.getItem('dongbusan_roster_demo_accounts_v1')")
    accs = json.loads(raw) if raw else {}
    check('가상 계정 저장(101·102)', '101' in accs and '102' in accs, list(accs.keys()))
    check('localStorage 에 평문 PIN 없음', ('1234' not in raw) and ('5678' not in raw))
    rec101 = accs.get('101', {})
    expect = hashlib.sha256(('dongbusan-roster-demo-v1|' + rec101.get('salt', '') + '|1234').encode('utf-8')).hexdigest()
    check('PIN 해시 = SHA-256(salt) 일치', rec101.get('hash') == expect and len(rec101.get('hash', '')) == 64, rec101.get('hash'))
    vec = page.evaluate("window.RosterAuth._sha256Hex('abc')")
    check('내장 SHA-256 테스트 벡터(abc)', vec == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad', vec)

    page.click('#logout-btn')
    page.wait_for_timeout(200)
    page.fill('#login-no', '101'); page.fill('#login-pin', '1234')
    page.click('#login-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    check('102 로그아웃 후 101 재로그인 성공', page.inner_text('#acct-no').strip() == '내 번호 101번')

    check('콘솔 오류 0건', len(console_errors) == 0, console_errors[:8])
    check('페이지 오류 0건', len(page_errors) == 0, page_errors[:5])
    check('로컬 요청 실패 0건', len(failed_reqs) == 0, failed_reqs[:5])
    ctx.close()

    # ── H. file:// 로도 동작하는지 ──────────────────────────────────
    ctx2 = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p2 = ctx2.new_page()
    errs2 = []
    p2.on('console', lambda m: errs2.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    p2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    p2.goto('file://' + SITE + '/index.html', wait_until='load')
    p2.wait_for_timeout(400)
    ok_gate = p2.is_visible('#screen-gate')
    p2.click('#gate-tab-register')
    p2.fill('#reg-no', '103'); p2.fill('#reg-pin', '2468'); p2.fill('#reg-team', 'DEMO')
    p2.click('#register-submit')
    try:
        p2.wait_for_selector('#screen-roster', state='visible', timeout=5000)
        ok_roster = p2.is_visible('#screen-roster') and p2.inner_text('#acct-no').strip() == '내 번호 103번'
    except Exception as e:
        ok_roster = False
        print('  file:// wait error:', str(e)[:120])
    check('file:// 열기 → 게이트 → 등록 동작', ok_gate and ok_roster)
    check('file:// 콘솔 오류 0건', len(errs2) == 0, errs2[:5])
    ctx2.close()
    browser.close()

httpd.shutdown()
passed = sum(1 for _, ok in results if ok)
failed = [(n) for n, ok in results if not ok]
print('\n==== TOTAL %d PASS / %d FAIL ====' % (passed, len(failed)))
for n in failed:
    print('FAILED:', n)
sys.exit(1 if failed else 0)
