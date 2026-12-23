# -*- coding: utf-8 -*-
"""배치표참고용 · Supabase 연결 모드(Supabase RPC) 클라이언트 경로 검증
실제 Supabase(sluupjpyaacppgukrkpu)에는 아무것도 실행하지 않고,
config.js 의 복사본에 가짜 주소(https://mock.supabase.co)를 넣은 뒤 Playwright route 로 응답을 흉내 낸다.
확인 내용: RPC 이름·헤더(apikey/Authorization)·요청 본문 · 응답 처리 · 샘플 배지 숨김 · 세션/새로고침 · 오류 처리
"""
import functools, http.server, threading, json, shutil, os, sys, re, urllib.parse
from playwright.sync_api import sync_playwright

SHEET_DATA_URL = 'data:image/svg+xml;charset=utf-8,' + urllib.parse.quote(
    '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1350">'
    '<rect width="1800" height="1350" fill="#ffffff"/>'
    '<text x="120" y="240" font-size="120" fill="#24181e">SAMPLE SHEET</text></svg>')

SRC = '/workspace/work/dongbusan-roster'
TMP_SITE = '/workspace/tmp/dongbusan-build/live-mock-site'
DL_TMP = '/workspace/tmp/dongbusan-build'

if os.path.exists(TMP_SITE):
    shutil.rmtree(TMP_SITE)
shutil.copytree(SRC, TMP_SITE, ignore=shutil.ignore_patterns('tests', 'README.md', '.git'))

with open(os.path.join(TMP_SITE, 'js', 'config.js'), 'r', encoding='utf-8') as f:
    cfg = f.read()
# 실서비스 키가 채워져 있어도 mock 주소/키로 덮어써서 실제 Supabase 호출이 일어나지 않게 한다
cfg2 = re.sub(r"SUPABASE_URL:\s*'[^']*'", "SUPABASE_URL: 'https://mock.supabase.co'", cfg)
cfg2 = re.sub(r"SUPABASE_ANON_KEY:\s*'[^']*'", "SUPABASE_ANON_KEY: 'test-anon-key'", cfg2)
assert 'mock.supabase.co' in cfg2 and "SUPABASE_ANON_KEY: 'test-anon-key'" in cfg2
with open(os.path.join(TMP_SITE, 'js', 'config.js'), 'w', encoding='utf-8') as f:
    f.write(cfg2)

with open(os.path.join(TMP_SITE, 'js', 'sample-data.js'), 'r', encoding='utf-8') as f:
    sd = f.read().strip()
marker = 'window.SAMPLE_ROSTERS = '
idx = sd.index(marker)
SAMPLE = json.loads(sd[idx + len(marker):].rstrip(';').strip())

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass
class Quiet(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    def log_message(self, *a):
        pass

httpd = Quiet(('127.0.0.1', 0), functools.partial(Handler, directory=TMP_SITE))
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

calls = []
state = {'force_500': False}

def handle_route(route, request):
    body = {}
    try:
        body = json.loads(request.post_data or '{}')
    except Exception:
        body = {}
    calls.append({'url': request.url, 'headers': request.headers, 'body': body})
    name = request.url.rsplit('/', 1)[-1]
    if state['force_500']:
        route.fulfill(status=500, content_type='application/json', body=json.dumps({'message': 'boom'}))
        return

    resp = {'ok': False, 'code': 'unknown', 'message': 'unknown rpc'}
    if name == 'roster_register':
        if body.get('p_team_code') == 'TEAM-2027':
            resp = {'ok': True, 'caddy_no': body.get('p_caddy_no'), 'role': 'member'}
        else:
            resp = {'ok': False, 'code': 'bad_team_code', 'message': '팀 입장 코드가 맞지 않아요.'}
    elif name == 'roster_login':
        if body.get('p_pin') == '1234':
            resp = {'ok': True, 'caddy_no': body.get('p_caddy_no'), 'role': 'member'}
        else:
            resp = {'ok': False, 'code': 'bad_pin', 'message': 'PIN이 맞지 않아요. 다시 한번 확인해 주세요.'}
    elif name == 'roster_get_days':
        if body.get('p_pin') == '1234':
            days = [{'date': r['date'], 'data': r['data'], 'sheet_url': ''} for r in SAMPLE]
            days[-1]['sheet_url'] = SHEET_DATA_URL  # 12/24 원본 사진 주소가 있다고 가정
            resp = {'ok': True, 'caddy_no': body.get('p_caddy_no'), 'role': 'member', 'days': days}
        else:
            resp = {'ok': False, 'code': 'bad_pin', 'message': 'PIN이 맞지 않아요. 다시 한번 확인해 주세요.'}
    route.fulfill(status=200, content_type='application/json', body=json.dumps(resp, ensure_ascii=False))

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.route('https://mock.supabase.co/**', handle_route)
    page = ctx.new_page()
    console_errors = []
    page_errors = []
    page.on('console', lambda m: console_errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append('pageerror: ' + str(e)))

    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(300)
    check('연결 모드: 게이트 표시', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('연결 모드: 샘플 배지 숨김', page.is_hidden('#gate-demo-badge'))
    hint = page.inner_text('#reg-hint').strip()
    check('연결 모드: 등록 힌트 바뀜', ('운영자(관리자)' in hint) and ('DEMO' not in hint), hint)
    note = page.inner_text('#gate-note').strip()
    check('연결 모드: 안내 문구 바뀜', '서버에서 안전하게' in note, note)
    check('window.RosterAuth.isLive() = true', page.evaluate('window.RosterAuth.isLive()') is True)

    # 틀린 팀 코드
    page.click('#gate-tab-register')
    page.fill('#reg-no', '101'); page.fill('#reg-pin', '1234'); page.fill('#reg-team', 'WRONG')
    page.click('#register-submit')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    msg = page.inner_text('#gate-msg').strip()
    check('연결 모드: 틀린 팀 코드 거절(서버 응답)', '팀 입장 코드가 맞지 않아요' in msg, msg)

    # 맞는 팀 코드로 등록
    page.fill('#reg-team', 'TEAM-2027')
    page.click('#register-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('연결 모드: 등록 → 배치표 열림', page.is_visible('#screen-roster') and page.inner_text('#acct-no').strip() == '내 번호 101번')
    check('연결 모드: 서버 배치표 렌더(07:12 Hill)', page.inner_text('#hero-tee').strip() == '07:12' and page.inner_text('#hero-course').strip() == 'Hill')
    check('연결 모드: 배치표 화면 샘플 배지 숨김', page.is_hidden('#roster-demo-badge'))
    check('연결 모드: 101 강조 5칸', page.locator('.sh-c.me button[data-no="101"]').count() == 5, page.locator('.sh-c.me').count())
    ov = page.evaluate('({sw: document.documentElement.scrollWidth, vw: window.innerWidth})')
    check('연결 모드: 가로 넘침 없음', ov['sw'] <= ov['vw'], ov)

    # roster_days.sheet_url → 원본 배치표 사진 표시 + 라이트박스
    check('연결 모드: sheet_url 사진 표시', page.is_visible('#photo-box') and page.is_hidden('#photo-empty') and page.get_attribute('#photo-img', 'src').startswith('data:image/svg+xml'), page.get_attribute('#photo-img', 'src')[:40] if page.get_attribute('#photo-img', 'src') else None)
    page.click('#photo-btn')
    page.wait_for_timeout(300)
    check('연결 모드: 사진 클릭 → 라이트박스 열림', page.is_visible('#lightbox'))
    page.click('#lb-close')
    page.wait_for_timeout(200)
    check('연결 모드: 라이트박스 닫힘', page.is_hidden('#lightbox'))

    rpc_names = [c['url'].rsplit('/', 1)[-1] for c in calls]
    check('RPC 호출 순서: register(틀림) → register(성공) → get_days', rpc_names[:3] == ['roster_register', 'roster_register', 'roster_get_days'], rpc_names)
    c0 = calls[0]
    check('RPC 주소 = {SUPABASE_URL}/rest/v1/rpc/roster_register', c0['url'] == 'https://mock.supabase.co/rest/v1/rpc/roster_register', c0['url'])
    check('RPC 헤더 apikey', c0['headers'].get('apikey') == 'test-anon-key', c0['headers'].get('apikey'))
    check('RPC 헤더 Authorization Bearer', c0['headers'].get('authorization') == 'Bearer test-anon-key', c0['headers'].get('authorization'))
    check('RPC 헤더 Content-Type', 'application/json' in c0['headers'].get('content-type', ''), c0['headers'].get('content-type'))
    check('roster_register 본문 파라미터', calls[1]['body'] == {'p_caddy_no': '101', 'p_pin': '1234', 'p_team_code': 'TEAM-2027'}, calls[1]['body'])
    c1 = calls[2]
    check('roster_get_days 본문 파라미터', c1['body'] == {'p_caddy_no': '101', 'p_pin': '1234'}, c1['body'])

    sess = page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v1')")
    sess_obj = json.loads(sess) if sess else {}
    check('연결 모드 세션(sessionStorage)에 번호·PIN 보관', sess_obj.get('caddyNo') == '101' and sess_obj.get('pin') == '1234', list(sess_obj.keys()))
    check('연결 모드: localStorage 에 계정 없음(서버가 계정 보관)', page.evaluate("localStorage.getItem('dongbusan_roster_demo_accounts_v1')") is None)

    # 새로고침 → 세션으로 get_days 재호출
    n_before = len(calls)
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('연결 모드: 새로고침 → 세션으로 자동 복원', page.inner_text('#acct-no').strip() == '내 번호 101번' and len(calls) == n_before + 1 and calls[-1]['url'].endswith('/roster_get_days'), len(calls) - n_before)

    # 로그아웃 → 틀린 PIN → 맞는 PIN
    page.click('#logout-btn')
    page.wait_for_timeout(200)
    check('연결 모드: 로그아웃 → 게이트 + 세션 삭제', page.is_visible('#screen-gate') and page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v1')") is None)
    page.fill('#login-no', '101'); page.fill('#login-pin', '0000')
    page.click('#login-submit')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    msg = page.inner_text('#gate-msg').strip()
    check('연결 모드: 틀린 PIN 거절(서버 응답)', 'PIN이 맞지 않아요' in msg, msg)
    page.fill('#login-pin', '1234')
    page.click('#login-submit')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    check('연결 모드: 맞는 PIN 로그인', page.inner_text('#acct-no').strip() == '내 번호 101번')

    # 서버 500 오류 처리
    check('콘솔 오류 0건 (500 강제 전까지)', len(console_errors) == 0, console_errors[:5])
    page.click('#logout-btn')
    page.wait_for_timeout(200)
    state['force_500'] = True
    page.fill('#login-no', '101'); page.fill('#login-pin', '1234')
    page.click('#login-submit')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    msg = page.inner_text('#gate-msg').strip()
    check('연결 모드: HTTP 500 → 친절한 오류 안내', '연결에 실패했어요' in msg, msg)
    check('연결 모드: 오류 시 게이트 유지', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    state['force_500'] = False

    other_errors = [e for e in console_errors if 'status of 500' not in e]
    check('콘솔 오류 0건 (의도한 500 응답 1건 제외)', len(other_errors) == 0, other_errors[:5])
    check('페이지 오류 0건', len(page_errors) == 0, page_errors[:5])
    browser.close()

httpd.shutdown()
passed = sum(1 for _, ok in results if ok)
failed = [n for n, ok in results if not ok]
print('\n==== TOTAL %d PASS / %d FAIL ====' % (passed, len(failed)))
for n in failed:
    print('FAILED:', n)
sys.exit(1 if failed else 0)
