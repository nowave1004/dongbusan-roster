# -*- coding: utf-8 -*-
"""배치표참고용 v2 (초간단 2코드) · 실서비스 라이브(GitHub Pages) 360x800 검증

대상: https://nowave1004.github.io/dongbusan-roster/ (실제 라이브 페이지 · 읽기 전용)
  - 게이트: 입장 코드 1칸 · 입장하기 · 안내문 · 관리 버튼 · 나루TR 링크 · 샘플 배지 숨김 · 가로 넘침 0
  - 관리 클릭 → 마스터 관리창(1단계) 열림 → 실제 RPC 호출이 PGRST202(대기 안내) 또는 master_not_configured 를
    화면에 부드럽게 표시하는지 확인 (앱이 죽지 않음 · 게이트 유지)
  - 입장 코드에 가짜 코드를 넣어 실제 RPC 호출 → 대기 안내 / bad_code / not_configured 중 하나를 부드럽게 표시
  - 라이트·다크 모드 모두 가로 넘침 0 · 페이지 오류 0
  - 스크린샷: /workspace/downloads/dongbusan-v2-gate-360.png · /workspace/downloads/dongbusan-v2-master-360.png
"""
import json, os, sys, re
from playwright.sync_api import sync_playwright

LIVE = 'https://nowave1004.github.io/dongbusan-roster/'
DL = '/workspace/downloads'
TMP = '/workspace/tmp/dongbusan-build'
os.makedirs(DL, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

PGRST202_MSG = '서버 코드 기능 업데이트 대기 중입니다. 관리자가 SQL 설정을 마치면 바로 이용할 수 있어요.'
ALLOWED_MASTER_MSG = [PGRST202_MSG, '마스터 코드가 맞지 않아요.', '마스터 코드가 아직 설정되지 않았어요.']
ALLOWED_ENTRY_MSG = [PGRST202_MSG, '입장 코드가 맞지 않아요.', '입장 코드가 아직 설정되지 않았어요. 관리자에게 문의해 주세요.']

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

def wait_visible_text(page, sel):
    page.wait_for_selector(sel, state='visible', timeout=8000)
    page.wait_for_timeout(150)
    return norm(page.inner_text(sel))

with sync_playwright() as p:
    browser = p.chromium.launch()

    # ── 라이트 모드 ────────────────────────────────────────────────────
    ctx = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='light')
    page = ctx.new_page()
    console_errors = []
    page_errors = []
    rpc_log = []
    page.on('console', lambda m: console_errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append('pageerror: ' + str(e)))
    page.on('response', lambda r: rpc_log.append({'url': r.url.rsplit('/', 1)[-1], 'status': r.status}) if '/rest/v1/rpc/' in r.url else None)

    resp = page.goto(LIVE, wait_until='networkidle')
    page.wait_for_timeout(400)
    check('라이브 페이지 HTTP 200', resp is not None and resp.status == 200, resp.status if resp else None)
    check('라이브 URL 확정', page.url.startswith(LIVE), page.url)
    check('v2 빌드 확인: script ?v=20261223-v2', page.evaluate("Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src')).join(',')").count('?v=20261223-v2') == 3,
          page.evaluate("Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src')).join(',')"))

    # 게이트 화면
    check('게이트 표시 · 배치표 숨김', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('제목 = 배치표참고용', norm(page.inner_text('#gate-title')) == '배치표참고용')
    check('부제 = 동부산 캐디 배치표 · 내 자리와 기상 시간을 한눈에', norm(page.inner_text('.gate-sub')) == '동부산 캐디 배치표 · 내 자리와 기상 시간을 한눈에')
    check('입장 코드 1칸만 존재 · type=password · enterkeyhint=go',
          page.locator('#gate-form input').count() == 1 and page.locator('#entry-code').count() == 1 and
          page.get_attribute('#entry-code', 'type') == 'password' and page.get_attribute('#entry-code', 'enterkeyhint') == 'go')
    check('입장하기 버튼', norm(page.inner_text('#gate-submit')) == '입장하기')
    gate_text = norm(page.inner_text('#screen-gate'))
    check('탭·캐디 번호·PIN 없음', all(x not in gate_text for x in ['로그인', '처음 등록', '캐디 번호', 'PIN']) and
          page.locator('#gate-tab-login, #gate-tab-register, #login-no, #login-pin, #reg-no, #reg-pin, #reg-team').count() == 0)
    check('안내문 문구', norm(page.inner_text('.gate-footnote')) == '코드는 서버에서 안전하게 확인되고, 이 브라우저에는 남지 않아요.', page.inner_text('.gate-footnote'))
    check('관리 버튼 보임 · 문구 = 관리', page.is_visible('#gate-admin-btn') and norm(page.inner_text('#gate-admin-btn')) == '관리')
    g_link = page.locator('#screen-gate .naurutr-foot a')
    check('게이트 나루TR 링크 (주소·새 창·문구)',
          g_link.count() == 1 and g_link.is_visible() and g_link.get_attribute('href') == 'https://narouter.kr/portfolio/' and
          g_link.get_attribute('target') == '_blank' and g_link.get_attribute('rel') == 'noopener' and
          '우리 동네 알짜 정보 · 나·루터(나루TR)' in norm(g_link.inner_text()))
    check('robots noindex, nofollow', page.get_attribute('meta[name="robots"]', 'content') == 'noindex, nofollow')
    check('실서비스: 샘플 배지 숨김', page.is_hidden('#gate-demo-badge') and page.is_hidden('#roster-demo-badge'))
    check('window.RosterAuth.isLive() = true', page.evaluate('window.RosterAuth.isLive()') is True)
    check('페이지 열기만으로 RPC 호출 0건', len(rpc_log) == 0, rpc_log)
    no_overflow(page, '게이트(라이트)')
    page.screenshot(path=os.path.join(DL, 'dongbusan-v2-gate-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-v2-gate-360.png'))

    # 눈 아이콘 토글
    page.click('#entry-eye')
    page.wait_for_timeout(100)
    check('눈 아이콘 → 코드 보이기', page.get_attribute('#entry-code', 'type') == 'text' and page.get_attribute('#entry-eye', 'aria-pressed') == 'true')
    page.click('#entry-eye')
    page.wait_for_timeout(100)
    check('눈 아이콘 → 다시 가리기', page.get_attribute('#entry-code', 'type') == 'password')

    # 관리 클릭 → 마스터 관리창 1단계
    page.click('#gate-admin-btn')
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('관리 클릭 → 마스터 관리창 열림 (1단계)', page.is_visible('#master-modal') and page.is_visible('#master-step1') and page.is_hidden('#master-step2'))
    check('관리창 제목 = 마스터 관리 · 관리 모드 열기 버튼',
          norm(page.inner_text('#master-title')) == '마스터 관리' and norm(page.inner_text('#master-open-btn')) == '관리 모드 열기')
    no_overflow(page, '관리창 1단계(라이트)')
    page.screenshot(path=os.path.join(DL, 'dongbusan-v2-master-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-v2-master-360.png'))

    # 실제 RPC 호출 (가짜 마스터 코드 → 아무것도 바뀌지 않음)
    page.fill('#master-code', 'probe-wrong-master-code')
    page.click('#master-open-btn')
    msg = wait_visible_text(page, '#master-step1-msg')
    check('실제 RPC: 마스터 확인 → 부드러운 안내 (PGRST202 대기 또는 코드 불일치)', msg in ALLOWED_MASTER_MSG and page.is_hidden('#master-step2'), msg)
    check('실제 RPC: 마스터 확인 중 pageerror 없음', len(page_errors) == 0, page_errors[:3])

    page.click('#master-close-x')
    page.wait_for_timeout(150)
    check('관리창 ✕ 닫기 → 게이트 유지', page.is_hidden('#master-modal') and page.is_visible('#screen-gate'))

    # 게이트에서 가짜 입장 코드 → 실제 RPC 호출
    page.fill('#entry-code', 'probe-wrong-entry-code')
    page.click('#gate-submit')
    msg = wait_visible_text(page, '#gate-msg')
    check('실제 RPC: 입장하기 → 부드러운 안내 (PGRST202 대기 또는 코드 불일치)', msg in ALLOWED_ENTRY_MSG, msg)
    check('실제 RPC: 입장 실패 → 게이트 유지 · 세션 없음', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster') and page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") is None)
    rpc_names = [(r['url'], r['status']) for r in rpc_log]
    check('실제 RPC 호출 기록: roster_master_verify · roster_enter_with_code', [n for n, _ in rpc_names] == ['roster_master_verify', 'roster_enter_with_code'], rpc_names)
    if rpc_names and all(s == 404 for _, s in rpc_names):
        print('  (안내) 현재 서버는 v2 SQL 실행 전 → 두 RPC 모두 HTTP 404 PGRST202 (앱이 대기 안내로 처리)')

    # 콘솔 오류: v2 SQL 실행 전 실제 404 리소스 로그만 제외하고 0건이어야 한다
    expected = [e for e in console_errors if ('status of 404' in e) or ('status of 500' in e)]
    other = [e for e in console_errors if e not in expected]
    check('콘솔 오류 0건 (v2 SQL 실행 전 예상 404 리소스 로그 %d건 제외)' % len(expected), len(other) == 0, other[:5])
    check('페이지 오류 0건', len(page_errors) == 0, page_errors[:3])
    ctx.close()

    # ── 다크 모드 ──────────────────────────────────────────────────────
    ctxd = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    pd = ctxd.new_page()
    errs_d = []
    pd.on('console', lambda m: errs_d.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    pd.on('pageerror', lambda e: errs_d.append('pageerror: ' + str(e)))
    pd.goto(LIVE, wait_until='networkidle')
    pd.wait_for_timeout(400)
    bg = pd.evaluate('getComputedStyle(document.body).backgroundColor')
    check('다크 모드: 배경이 어두운 색', bg == 'rgb(29, 19, 24)', bg)
    no_overflow(pd, '게이트(다크)')
    pd.screenshot(path=TMP + '/shot-live-v2-gate-dark.png')
    pd.click('#gate-admin-btn')
    pd.wait_for_selector('#master-modal', state='visible', timeout=5000)
    pd.wait_for_timeout(200)
    no_overflow(pd, '관리창 1단계(다크)')
    pd.screenshot(path=TMP + '/shot-live-v2-master-dark.png')
    pd.click('#master-close-x')
    pd.wait_for_timeout(150)
    check('다크 모드: 페이지/콘솔 오류 0건', len(errs_d) == 0, errs_d[:3])
    ctxd.close()
    browser.close()

passed = sum(1 for _, ok in results if ok)
failed = [n for n, ok in results if not ok]
print('\n==== TOTAL %d PASS / %d FAIL ====' % (passed, len(failed)))
for n in failed:
    print('FAILED:', n)
sys.exit(1 if failed else 0)
