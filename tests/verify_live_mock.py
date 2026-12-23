# -*- coding: utf-8 -*-
"""배치표참고용 v2 (초간단 2코드) · Supabase 연결 모드(RPC) 클라이언트 경로 검증

실제 Supabase(sluupjpyaacppgukrkpu)에는 아무것도 실행하지 않고,
config.js 복사본의 주소를 https://mock.supabase.co 로 바꾼 뒤 Playwright route 로 응답을 흉내 낸다.

확인 내용:
  1) v2 SQL 실행 전 상태(PGRST202 · HTTP 404)에서 앱이 죽지 않고 "대기 중" 안내를 보여 준다
  2) 입장 코드 1칸 · 관리창(마스터 코드 확인 → 일반/마스터 코드 변경 · 토큰 갱신으로 연속 저장)
  3) 변경 즉시 기존 코드 무효 · 새 코드 입장 · 배치표 렌더 · 원본 사진 라이트박스
  4) 마스터로 입장 → 헤더 '관리' → 이미 열린 관리창 · 배치표 보기 · 새로고침 유지
  5) not_configured / master_not_configured / HTTP 500 안내
  6) RPC 이름 · 헤더(apikey/Authorization) · 요청 본문 · 세션(sessionStorage)
  스크린샷: /workspace/downloads/dongbusan-v2-master-panel-mock-360.png (열린 마스터 관리창)
"""
import functools, http.server, threading, json, shutil, os, sys, re, urllib.parse
from playwright.sync_api import sync_playwright

SHEET_DATA_URL = 'data:image/svg+xml;charset=utf-8,' + urllib.parse.quote(
    '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1350">'
    '<rect width="1800" height="1350" fill="#ffffff"/>'
    '<text x="120" y="240" font-size="120" fill="#24181e">SAMPLE SHEET</text></svg>')

SRC = '/workspace/work/dongbusan-roster'
DL = '/workspace/downloads'
DL_TMP = '/workspace/tmp/dongbusan-build'
os.makedirs(DL, exist_ok=True)
os.makedirs(DL_TMP, exist_ok=True)
TMP_SITE = os.path.join(DL_TMP, 'live-mock-site')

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
dec = json.JSONDecoder()
SAMPLE, _ = dec.raw_decode(sd[idx + len(marker):])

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

def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()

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

PGRST202_MSG = '서버 코드 기능 업데이트 대기 중입니다. 관리자가 SQL 설정을 마치면 바로 이용할 수 있어요.'

calls = []
state = {
    'team_code': 'TEAM-2027',
    'master_code': 'MASTER-2027',
    'pgrst202': False,
    'force_500': False,
}

def mock_days():
    days = [{'date': r['date'], 'data': r['data'], 'sheet_url': ''} for r in SAMPLE]
    days[-1]['sheet_url'] = SHEET_DATA_URL  # 12/24 원본 사진 주소가 있다고 가정
    return days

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
    if state['pgrst202']:
        # v2 SQL 을 아직 실행하지 않은 실제 Supabase 가 돌려주는 모양 그대로 (HTTP 404 + PGRST202)
        route.fulfill(status=404, content_type='application/json', body=json.dumps({
            'code': 'PGRST202',
            'details': 'Searched for the function public.%s with parameter p_code or with a single unnamed json/jsonb parameter, but no matches were found in the schema cache.' % name,
            'hint': None,
            'message': 'Could not find the function public.%s(p_code) in the schema cache' % name
        }, ensure_ascii=False))
        return

    resp = {'ok': False, 'code': 'unknown', 'message': 'unknown rpc'}
    if name == 'roster_enter_with_code':
        code = (body.get('p_code') or '').strip()
        if not state['team_code'] and not state['master_code']:
            resp = {'ok': False, 'code': 'not_configured', 'message': '입장 코드가 아직 설정되지 않았어요. 관리자에게 문의해 주세요.'}
        elif state['team_code'] and code == state['team_code']:
            resp = {'ok': True, 'role': 'member', 'days': mock_days()}
        elif state['master_code'] and code == state['master_code']:
            resp = {'ok': True, 'role': 'master', 'days': mock_days()}
        else:
            resp = {'ok': False, 'code': 'bad_code', 'message': '입장 코드가 맞지 않아요.'}
    elif name == 'roster_master_verify':
        code = (body.get('p_master_code') or '').strip()
        if not state['master_code']:
            resp = {'ok': False, 'code': 'master_not_configured', 'message': '마스터 코드가 아직 설정되지 않았어요.'}
        elif code == state['master_code']:
            resp = {'ok': True}
        else:
            resp = {'ok': False, 'code': 'bad_master_code', 'message': '마스터 코드가 맞지 않아요.'}
    elif name == 'roster_master_update_codes':
        mc = (body.get('p_master_code') or '').strip()
        nt = (body.get('p_new_team_code') or '').strip()
        nm = (body.get('p_new_master_code') or '').strip()
        if not state['master_code']:
            resp = {'ok': False, 'code': 'master_not_configured', 'message': '마스터 코드가 아직 설정되지 않았어요.'}
        elif mc != state['master_code']:
            resp = {'ok': False, 'code': 'bad_master_code', 'message': '마스터 코드가 맞지 않아요.'}
        elif not nt and not nm:
            resp = {'ok': False, 'code': 'no_new_code', 'message': '변경할 새 입장 코드를 입력해 주세요.'}
        elif (nt and not (4 <= len(nt) <= 32)) or (nm and not (4 <= len(nm) <= 32)):
            resp = {'ok': False, 'code': 'invalid_team_code' if nt else 'invalid_master_code',
                    'message': '일반 입장 코드는 4~32자로 입력해 주세요.' if nt else '마스터 입장 코드는 4~32자로 입력해 주세요.'}
        elif (nt and nm and nt == nm) or (nt and nt == state['master_code']) or (nm and nm == state['team_code']):
            resp = {'ok': False, 'code': 'same_code', 'message': '일반 입장 코드와 마스터 입장 코드는 서로 다르게 정해 주세요.'}
        else:
            if nt: state['team_code'] = nt
            if nm: state['master_code'] = nm
            if nt and nm: msg = '일반 입장 코드와 마스터 입장 코드를 변경했어요.'
            elif nt: msg = '일반 입장 코드를 변경했어요. 기존 코드는 이제 무효예요.'
            else: msg = '마스터 입장 코드를 변경했어요. 기존 마스터 코드는 이제 무효예요.'
            resp = {'ok': True, 'updated_team': bool(nt), 'updated_master': bool(nm), 'message': msg}
    route.fulfill(status=200, content_type='application/json', body=json.dumps(resp, ensure_ascii=False))

def rpc_calls(name):
    return [c for c in calls if c['url'].rsplit('/', 1)[-1] == name]

def gate_code(page, code):
    page.fill('#entry-code', code)
    page.click('#gate-submit')

def wait_msg(page, sel):
    page.wait_for_selector(sel, state='visible', timeout=5000)
    return norm(page.inner_text(sel))

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.route('https://mock.supabase.co/**', handle_route)
    page = ctx.new_page()
    console_errors = []
    page_errors = []
    page.on('console', lambda m: console_errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append('pageerror: ' + str(e)))

    # ── A. 게이트 (연결 모드) ─────────────────────────────────────────
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(300)
    check('연결 모드: 게이트 표시 · 배치표 숨김', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('연결 모드: 샘플 배지 숨김 (게이트)', page.is_hidden('#gate-demo-badge'))
    check('연결 모드: 입장 코드 1칸 · 입장하기 · 관리 버튼',
          page.locator('#gate-form input').count() == 1 and norm(page.inner_text('#gate-submit')) == '입장하기' and page.is_visible('#gate-admin-btn'))
    check('연결 모드: 안내문', norm(page.inner_text('.gate-footnote')) == '코드는 서버에서 안전하게 확인되고, 이 브라우저에는 남지 않아요.')
    check('window.RosterAuth.isLive() = true', page.evaluate('window.RosterAuth.isLive()') is True)
    check('연결 모드: 호출 0건 (페이지 열기만으로 RPC 없음)', len(calls) == 0, len(calls))
    no_overflow(page, '게이트(연결 모드)')

    # ── B. v2 SQL 실행 전 (PGRST202 · HTTP 404) → 대기 안내 ────────────
    state['pgrst202'] = True
    gate_code(page, 'TEAM-2027')
    msg = wait_msg(page, '#gate-msg')
    check('PGRST202: 입장 시도 → 서버 업데이트 대기 안내', msg == PGRST202_MSG, msg)
    check('PGRST202: 게이트 유지 · 세션 없음', page.is_visible('#screen-gate') and page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") is None)
    c = rpc_calls('roster_enter_with_code')[-1]
    check('RPC roster_enter_with_code 주소·본문 {p_code}', c['url'] == 'https://mock.supabase.co/rest/v1/rpc/roster_enter_with_code' and c['body'] == {'p_code': 'TEAM-2027'}, c['body'])
    check('RPC 헤더 apikey', c['headers'].get('apikey') == 'test-anon-key', c['headers'].get('apikey'))
    check('RPC 헤더 Authorization Bearer', c['headers'].get('authorization') == 'Bearer test-anon-key', c['headers'].get('authorization'))
    check('RPC 헤더 Content-Type', 'application/json' in c['headers'].get('content-type', ''), c['headers'].get('content-type'))

    page.click('#gate-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.fill('#master-code', 'MASTER-2027')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('PGRST202: 관리창 마스터 확인 → 서버 업데이트 대기 안내', msg == PGRST202_MSG and page.is_hidden('#master-step2'), msg)
    page.click('#master-close-x')
    page.wait_for_timeout(150)
    check('관리창 ✕ 닫기 → 게이트 유지', page.is_hidden('#master-modal') and page.is_visible('#screen-gate'))
    state['pgrst202'] = False

    # ── C. 틀린 코드 → 일반 입장 코드(TEAM-2027) 입장 ──────────────────
    gate_code(page, 'WRONG-CODE')
    msg = wait_msg(page, '#gate-msg')
    check('틀린 입장 코드 → 서버 bad_code 안내', msg == '입장 코드가 맞지 않아요.', msg)
    check('틀린 코드 → 게이트 유지', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))

    gate_code(page, 'TEAM-2027')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(350)
    check('TEAM-2027 입장 → 배치표 열림', page.is_visible('#screen-roster') and page.is_hidden('#screen-gate'))
    check('일반 입장: 마스터 배지/관리 버튼 숨김 · 샘플 배지 숨김',
          page.is_hidden('#role-badge') and page.is_hidden('#roster-admin-btn') and page.is_hidden('#roster-demo-badge'))
    chips = page.eval_on_selector_all('#chips .chip', 'els => els.map(e => e.textContent.trim())')
    check('서버 days 렌더: 날짜 칩 3일', chips == ['12/24 (목)', '12/23 (수)', '12/22 (화)'], chips)
    check('서버 days 렌더: 1부 10행 · 2부 20행', page.locator('#sheet1 .sh-row').count() == 11 and page.locator('#sheet2 .sh-row').count() == 21)
    sess_obj = json.loads(page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") or '{}')
    check('세션(sessionStorage): role member · code TEAM-2027 · masterCode 없음',
          sess_obj.get('role') == 'member' and sess_obj.get('code') == 'TEAM-2027' and sess_obj.get('masterCode') == '' and sess_obj.get('demo') is False, sess_obj)
    ls_dump = page.evaluate("JSON.stringify(Object.assign({}, localStorage))")
    check('localStorage 에 입장 코드 없음 (세션은 sessionStorage 만)', ('TEAM-2027' not in ls_dump) and page.evaluate("localStorage.getItem('dongbusan_roster_session_v2')") is None)
    c = rpc_calls('roster_enter_with_code')[-1]
    check('입장 RPC 본문 = {p_code: TEAM-2027}', c['body'] == {'p_code': 'TEAM-2027'}, c['body'])
    no_overflow(page, '배치표(연결 모드 입장)')

    # 검색 → 선택 → 히어로
    page.fill('#search-input', '샘플C')
    page.wait_for_timeout(200)
    hit_txt = norm(page.eval_on_selector_all('#search-hits .hit', 'els => els.length ? els[0].innerText : ""'))
    check('검색 첫 결과 = 103 샘플C · 2번째 · 07:12 Lake', ('103 샘플C' in hit_txt and '2번째' in hit_txt and '07:12 Lake' in hit_txt), hit_txt)
    page.click('#search-hits .hit')
    page.wait_for_timeout(250)
    check('히어로: 선택한 캐디 07:12 Lake 기상 04:12',
          norm(page.inner_text('#hero-who')) == '선택한 캐디' and norm(page.inner_text('#hero-tee')) == '07:12' and norm(page.inner_text('#hero-course')) == 'Lake' and norm(page.inner_text('#hero-wake')) == '04:12')

    # sheet_url 원본 사진 → 라이트박스
    check('연결 모드: sheet_url 사진 표시', page.is_visible('#photo-box') and page.is_hidden('#photo-empty') and page.get_attribute('#photo-img', 'src').startswith('data:image/svg+xml'))
    page.click('#photo-btn')
    page.wait_for_timeout(300)
    check('연결 모드: 사진 클릭 → 라이트박스 열림', page.is_visible('#lightbox'))
    page.click('#lb-close')
    page.wait_for_timeout(200)
    check('연결 모드: 라이트박스 닫힘', page.is_hidden('#lightbox'))

    # 새로고침 → 세션 코드로 재입장
    n_before = len(calls)
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(350)
    check('연결 모드: 새로고침 → 세션 코드로 자동 재입장', page.is_visible('#screen-roster') and len(calls) == n_before + 1 and rpc_calls('roster_enter_with_code')[-1]['body'] == {'p_code': 'TEAM-2027'}, len(calls) - n_before)

    # 나가기 → 세션 삭제
    page.click('#logout-btn')
    page.wait_for_timeout(250)
    check('연결 모드: 나가기 → 게이트 · 세션 삭제', page.is_visible('#screen-gate') and page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") is None)

    # ── D. 마스터 관리창: 확인 → 일반/마스터 코드 변경 ──────────────────
    page.click('#gate-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.fill('#master-code', 'nope-nope')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('관리창: 틀린 마스터 코드 → 서버 bad_master_code 안내', msg == '마스터 코드가 맞지 않아요.' and page.is_hidden('#master-step2'), msg)
    page.fill('#master-code', 'MASTER-2027')
    page.click('#master-open-btn')
    page.wait_for_selector('#master-step2', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('관리창: 맞는 마스터 코드 → 2단계 열림', page.is_visible('#master-step2') and page.is_hidden('#master-step1'))
    c = rpc_calls('roster_master_verify')[-1]
    check('RPC roster_master_verify 본문 = {p_master_code: MASTER-2027}', c['body'] == {'p_master_code': 'MASTER-2027'}, c['body'])
    no_overflow(page, '관리창(2단계 열림)')
    page.screenshot(path=os.path.join(DL, 'dongbusan-v2-master-panel-mock-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-v2-master-panel-mock-360.png'))

    # 일반 입장 코드 변경 → TEAM-2028
    page.fill('#team-code-new', 'TEAM-2028')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    check('일반 입장 코드 변경 성공 토스트', '일반 입장 코드를 변경했어요' in norm(page.inner_text('#team-toast')), page.inner_text('#team-toast'))
    c = rpc_calls('roster_master_update_codes')[-1]
    check('RPC roster_master_update_codes 본문 (일반만 변경 · 마스터는 null)',
          c['body'] == {'p_master_code': 'MASTER-2027', 'p_new_team_code': 'TEAM-2028', 'p_new_master_code': None}, c['body'])

    # 마스터 입장 코드 변경 → MASTER-2028 (토큰 갱신)
    page.fill('#master-code-new', 'MASTER-2028')
    page.click('#master-save-btn')
    page.wait_for_function("document.getElementById('master-toast') && document.getElementById('master-toast').classList.contains('ok')", timeout=5000)
    check('마스터 입장 코드 변경 성공 토스트', '마스터 입장 코드를 변경했어요' in norm(page.inner_text('#master-toast')), page.inner_text('#master-toast'))
    c = rpc_calls('roster_master_update_codes')[-1]
    check('RPC roster_master_update_codes 본문 (마스터만 변경 · 일반은 null)',
          c['body'] == {'p_master_code': 'MASTER-2027', 'p_new_team_code': None, 'p_new_master_code': 'MASTER-2028'}, c['body'])

    # 재로그인 없이 바로 다음 저장 → 갱신된 마스터 코드로 호출
    page.fill('#team-code-new', 'TEAM-2029')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    c = rpc_calls('roster_master_update_codes')[-1]
    check('마스터 코드 변경 직후 재로그인 없이 다음 저장 성공 (새 마스터 코드로 호출)',
          c['body'] == {'p_master_code': 'MASTER-2028', 'p_new_team_code': 'TEAM-2029', 'p_new_master_code': None}, c['body'])

    page.click('#master-close-btn')
    page.wait_for_timeout(200)
    check('관리창 닫기 → 게이트 유지', page.is_hidden('#master-modal') and page.is_visible('#screen-gate'))

    # 기존 코드 무효 · 새 코드 입장 확인
    gate_code(page, 'TEAM-2027')
    msg = wait_msg(page, '#gate-msg')
    check('기존 일반 코드(TEAM-2027) 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'TEAM-2028')
    msg = wait_msg(page, '#gate-msg')
    check('중간 일반 코드(TEAM-2028) 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'MASTER-2027')
    msg = wait_msg(page, '#gate-msg')
    check('기존 마스터 코드(MASTER-2027) 입장 코드로도 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'TEAM-2029')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(250)
    check('새 일반 코드(TEAM-2029)로 입장 (member)', page.is_visible('#screen-roster') and page.is_hidden('#role-badge') and page.is_hidden('#roster-admin-btn'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)

    # ── E. 새 마스터 코드로 관리창 → 배치표 보기 (마스터로 입장) ─────────
    page.click('#gate-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.fill('#master-code', 'MASTER-2027')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('관리창: 기존 마스터 코드 거절', msg == '마스터 코드가 맞지 않아요.', msg)
    page.fill('#master-code', 'MASTER-2028')
    page.click('#master-open-btn')
    page.wait_for_selector('#master-step2', state='visible', timeout=5000)
    page.wait_for_timeout(150)
    page.click('#master-view-btn')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('관리창 [배치표 보기] → 마스터로 배치표 열림', page.is_hidden('#master-modal') and page.is_visible('#screen-roster'))
    check('마스터 입장: 마스터 모드 배지 + 헤더 관리 버튼', page.is_visible('#role-badge') and norm(page.inner_text('#role-badge')) == '마스터 모드' and page.is_visible('#roster-admin-btn'))
    c = rpc_calls('roster_enter_with_code')[-1]
    check('배치표 보기 RPC = roster_enter_with_code(MASTER-2028)', c['body'] == {'p_code': 'MASTER-2028'}, c['body'])
    sess_obj = json.loads(page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") or '{}')
    check('마스터 세션: role master · code/masterCode = MASTER-2028',
          sess_obj.get('role') == 'master' and sess_obj.get('code') == 'MASTER-2028' and sess_obj.get('masterCode') == 'MASTER-2028', sess_obj)
    no_overflow(page, '배치표(마스터 입장)')
    page.screenshot(path=DL_TMP + '/shot-v2-mock-roster-master.png')

    # 헤더 '관리' → 이미 열린 2단계 → 코드 변경 → 새로고침까지 유지
    n_verify = len(rpc_calls('roster_master_verify'))
    page.click('#roster-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('헤더 관리 → 이미 열린 2단계 (재확인 호출 없음)', page.is_visible('#master-step2') and page.is_hidden('#master-step1') and len(rpc_calls('roster_master_verify')) == n_verify)
    check('배치표 화면에서 연 관리창: 배치표 보기 숨김', page.is_hidden('#master-view-btn'))
    page.fill('#team-code-new', 'TEAM-2030')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    c = rpc_calls('roster_master_update_codes')[-1]
    check('마스터 세션에서 일반 코드 변경 성공', c['body'] == {'p_master_code': 'MASTER-2028', 'p_new_team_code': 'TEAM-2030', 'p_new_master_code': None}, c['body'])
    page.click('#master-close-btn')
    page.wait_for_timeout(200)

    page.reload(wait_until='networkidle')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('마스터 세션 새로고침 → 마스터 모드 유지', page.is_visible('#role-badge') and page.is_visible('#roster-admin-btn'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)

    # ── F. not_configured · master_not_configured · HTTP 500 ────────────
    saved_team, saved_master = state['team_code'], state['master_code']
    state['team_code'], state['master_code'] = '', ''
    gate_code(page, 'ANY-CODE')
    msg = wait_msg(page, '#gate-msg')
    check('not_configured: 입장 코드 미설정 안내', msg == '입장 코드가 아직 설정되지 않았어요. 관리자에게 문의해 주세요.', msg)
    page.click('#gate-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.fill('#master-code', 'ANY-MASTER')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('master_not_configured: 마스터 코드 미설정 안내', msg == '마스터 코드가 아직 설정되지 않았어요.', msg)
    page.click('#master-close-x')
    page.wait_for_timeout(150)
    state['team_code'], state['master_code'] = saved_team, saved_master

    state['force_500'] = True
    gate_code(page, 'TEAM-2030')
    page.wait_for_selector('#gate-msg', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    msg = norm(page.inner_text('#gate-msg'))
    check('HTTP 500 → 친절한 오류 안내', '연결에 실패했어요' in msg, msg)
    check('HTTP 500 → 게이트 유지', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    state['force_500'] = False

    # 콘솔 오류: 의도한 404(PGRST202) · 500 리소스 로그만 제외하고 0건
    expected = [e for e in console_errors if ('status of 404' in e) or ('status of 500' in e)]
    other_errors = [e for e in console_errors if e not in expected]
    check('콘솔 오류 0건 (의도한 404·500 리소스 로그 %d건 제외)' % len(expected), len(other_errors) == 0, other_errors[:5])
    check('페이지 오류 0건', len(page_errors) == 0, page_errors[:5])
    browser.close()

httpd.shutdown()
passed = sum(1 for _, ok in results if ok)
failed = [n for n, ok in results if not ok]
print('\n==== TOTAL %d PASS / %d FAIL ====' % (passed, len(failed)))
for n in failed:
    print('FAILED:', n)
sys.exit(1 if failed else 0)
