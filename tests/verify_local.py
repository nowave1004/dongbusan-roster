# -*- coding: utf-8 -*-
"""배치표참고용 v2 (초간단 2코드) · 로컬 샘플 체험 모드 검증 (Playwright · 360x800 모바일)
- 게이트: 입장 코드 1칸 · 입장하기 · 안내문 · 관리 버튼 · 나루TR 링크 · 눈 아이콘 토글
- 틀린 코드 거절 → 일반 코드(DEMO) 입장 → 배치표 렌더(검색·강조·기상 시간) → 새로고침 유지 → 나가기
- 마스터 관리창: 마스터 코드 확인 → 일반 코드 변경(기존 코드 무효·새 코드 입장) → 마스터 코드 변경(토큰 갱신·재로그인 없이 연속 저장)
- 마스터 코드로 입장 → '마스터 모드' 배지 + 헤더 '관리' 버튼 → 관리창 바로 열림
- localStorage 에 평문 코드 없음 · sessionStorage 세션만 · 콘솔/페이지 오류 0 · 가로 넘침 0
- 스크린샷: /workspace/downloads/dongbusan-v2-gate-360.png (+ 다크 모드/관리창은 작업 폴더)
"""
import functools, http.server, threading, json, hashlib, os, sys, re, shutil
from playwright.sync_api import sync_playwright

SRC = '/workspace/work/dongbusan-roster'
DL = '/workspace/downloads'
TMP = '/workspace/tmp/dongbusan-build'
os.makedirs(TMP, exist_ok=True)
os.makedirs(DL, exist_ok=True)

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

def gate_code(page, code):
    page.fill('#entry-code', code)
    page.click('#gate-submit')

def wait_msg(page, sel):
    page.wait_for_selector(sel, state='visible', timeout=5000)
    return norm(page.inner_text(sel))

def open_panel(page, btn):
    page.click(btn)
    page.wait_for_selector('#master-modal', state='visible', timeout=5000)
    page.wait_for_timeout(150)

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

    # ── A. 게이트 화면 (입장 코드 1칸 · 깔끔) ───────────────────────────
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(300)
    check('게이트 화면 표시 · 배치표 숨김', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('제목 = 배치표참고용', norm(page.inner_text('#gate-title')) == '배치표참고용', page.inner_text('#gate-title'))
    check('부제 = 동부산 캐디 배치표 · 내 자리와 기상 시간을 한눈에',
          norm(page.inner_text('.gate-sub')) == '동부산 캐디 배치표 · 내 자리와 기상 시간을 한눈에', page.inner_text('.gate-sub'))
    check('입장 코드 입력 1칸만 존재', page.locator('#gate-form input').count() == 1 and page.locator('#entry-code').count() == 1,
          page.locator('#gate-form input').count())
    check('입장 코드 칸: type=password · enterkeyhint=go', page.get_attribute('#entry-code', 'type') == 'password' and page.get_attribute('#entry-code', 'enterkeyhint') == 'go')
    check('입장 코드 라벨', norm(page.inner_text('label[for="entry-code"]')) == '입장 코드', page.inner_text('label[for="entry-code"]'))
    check('입장하기 버튼', norm(page.inner_text('#gate-submit')) == '입장하기' and page.get_attribute('#gate-submit', 'type') == 'submit', page.inner_text('#gate-submit'))
    gate_text = norm(page.inner_text('#screen-gate'))
    check('탭·캐디 번호·PIN 흔적 없음',
          all(x not in gate_text for x in ['로그인', '처음 등록', '캐디 번호', 'PIN']) and
          page.locator('#gate-tab-login, #gate-tab-register, #login-no, #login-pin, #reg-no, #reg-pin, #reg-team, #gate-form-login, #gate-form-register').count() == 0)
    check('안내문 문구', norm(page.inner_text('.gate-footnote')) == '코드는 서버에서 안전하게 확인되고, 이 브라우저에는 남지 않아요.', page.inner_text('.gate-footnote'))
    check('관리 버튼 (조용한 링크)', page.is_visible('#gate-admin-btn') and norm(page.inner_text('#gate-admin-btn')) == '관리', page.inner_text('#gate-admin-btn'))
    g_link = page.locator('#screen-gate .naurutr-foot a')
    check('게이트 나루TR 링크 존재', g_link.count() == 1 and g_link.is_visible())
    check('게이트 나루TR 링크 주소/새 창', g_link.get_attribute('href') == 'https://narouter.kr/portfolio/' and g_link.get_attribute('target') == '_blank' and g_link.get_attribute('rel') == 'noopener')
    check('게이트 나루TR 링크 문구', '우리 동네 알짜 정보 · 나·루터(나루TR)' in norm(g_link.inner_text()), g_link.inner_text())
    check('robots noindex, nofollow', page.get_attribute('meta[name="robots"]', 'content') == 'noindex, nofollow')
    check('로컬 체험 모드: 샘플 배지 표시', page.is_visible('#gate-demo-badge') and norm(page.inner_text('#gate-demo-badge')) == '샘플 체험 데이터 · 실제 이름 0건')
    check('로컬 체험 모드: isLive() = false', page.evaluate('window.RosterAuth.isLive()') is False)
    no_overflow(page, '게이트')
    page.screenshot(path=os.path.join(DL, 'dongbusan-v2-gate-360.png'))
    print('saved', os.path.join(DL, 'dongbusan-v2-gate-360.png'))

    # 눈 아이콘 토글
    page.click('#entry-eye')
    page.wait_for_timeout(100)
    check('눈 아이콘 → 입장 코드 보이기', page.get_attribute('#entry-code', 'type') == 'text' and page.get_attribute('#entry-eye', 'aria-pressed') == 'true')
    page.click('#entry-eye')
    page.wait_for_timeout(100)
    check('눈 아이콘 → 다시 가리기', page.get_attribute('#entry-code', 'type') == 'password' and page.get_attribute('#entry-eye', 'aria-pressed') == 'false')

    # ── B. 빈 코드 · 틀린 코드 거절 ─────────────────────────────────────
    page.click('#gate-submit')
    msg = wait_msg(page, '#gate-msg')
    check('빈 코드 → 안내', '입장 코드를 입력해 주세요.' in msg, msg)
    gate_code(page, 'NOPE-0000')
    msg = wait_msg(page, '#gate-msg')
    check('틀린 코드 거절 메시지', msg == '입장 코드가 맞지 않아요.', msg)
    check('틀린 코드 → 게이트 유지', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('틀린 코드 → sessionStorage 세션 없음', page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") is None)

    # ── C. 일반 입장 코드(DEMO) 입장 → 배치표 ────────────────────────────
    gate_code(page, 'DEMO')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(350)
    check('DEMO 입장 → 배치표 화면 열림', page.is_visible('#screen-roster') and page.is_hidden('#screen-gate'))
    check('일반 입장: 마스터 배지 숨김 · 헤더 관리 버튼 숨김', page.is_hidden('#role-badge') and page.is_hidden('#roster-admin-btn'))
    check('일반 입장: 배치표 화면 샘플 배지', page.is_visible('#roster-demo-badge'))
    check('입장 직후 안내 문구 · 히어로 숨김', page.is_visible('#guide-line') and page.is_hidden('#hero-card'))
    chips = page.eval_on_selector_all('#chips .chip', 'els => els.map(e => e.textContent.trim())')
    check('날짜 칩 3일 (12/24·12/23·12/22)', chips == ['12/24 (목)', '12/23 (수)', '12/22 (화)'], chips)
    check('기본 날짜 = 12/24 (목)', norm(page.inner_text('#chips .chip.on')) == '12/24 (목)')
    h1 = page.eval_on_selector_all('#sheet1 .sh-head > *', 'els => els.map(e => e.textContent.trim())')
    check('1부 시간표 머리글 시간|Hill|Lake|Valley', h1 == ['시간', 'Hill', 'Lake', 'Valley'], h1)
    check('1부 시간표 10행', page.locator('#sheet1 .sh-row').count() == 11, page.locator('#sheet1 .sh-row').count())
    check('2부 시간표 20행', page.locator('#sheet2 .sh-row').count() == 21, page.locator('#sheet2 .sh-row').count())
    check('입장 직후 강조(.me/.view) 0칸', page.locator('.sh-c.me, .sh-c.view').count() == 0)
    sess = page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')")
    sess_obj = json.loads(sess) if sess else {}
    check('세션(sessionStorage): 역할 member · 코드 DEMO', sess_obj.get('role') == 'member' and sess_obj.get('code') == 'DEMO' and sess_obj.get('masterCode') == '', sess_obj)
    ls_dump = page.evaluate("JSON.stringify(Object.assign({}, localStorage))")
    check('localStorage 에 평문 코드(DEMO/MASTER) 없음', ('DEMO' not in ls_dump) and ('MASTER' not in ls_dump), ls_dump[:200])
    check('localStorage: 데모 코드는 salt+hash 로만', page.evaluate("(() => { const o = JSON.parse(localStorage.getItem('dongbusan_roster_demo_codes_v2')||'{}'); return !!(o.team && o.team.salt && o.team.hash && o.master && o.master.salt && o.master.hash); })()"))
    no_overflow(page, '배치표(입장 직후)')

    # 검색 → 선택 강조 → 히어로
    page.fill('#search-input', '샘플C')
    page.wait_for_timeout(200)
    hits = page.eval_on_selector_all('#search-hits .hit', 'els => els.map(e => e.innerText.replace(/\\s+/g, " ").trim())')
    check('이름 검색 결과 표시 (12/24 · 103 샘플C 6건)', page.is_visible('#search-hits') and len(hits) == 6 and all(('103' in h and '샘플C' in h) for h in hits), hits[:2])
    check('첫 검색 결과 = 103 샘플C · 2번째 · 07:12 Lake', ('103 샘플C' in hits[0] and '2번째' in hits[0] and '07:12 Lake' in hits[0]), hits[0] if hits else '')
    page.click('#search-hits .hit')
    page.wait_for_timeout(250)
    check('검색 결과 클릭 → 히어로 표시', page.is_visible('#hero-card') and page.is_hidden('#guide-line'))
    check('히어로: 선택한 캐디 · 07:12 · Lake · 기상 04:12',
          norm(page.inner_text('#hero-who')) == '선택한 캐디' and norm(page.inner_text('#hero-tee')) == '07:12' and norm(page.inner_text('#hero-course')) == 'Lake' and norm(page.inner_text('#hero-wake')) == '04:12',
          ' / '.join([page.inner_text('#hero-who'), page.inner_text('#hero-tee'), page.inner_text('#hero-course'), page.inner_text('#hero-wake')]))
    rest = norm(page.inner_text('#hero-rest'))
    check('히어로: 2번째 · 카트 3번', ('2번째' in rest and '카트 3번' in rest), rest)
    check('히어로 배지 = 103 샘플C · 카트 3번', norm(page.inner_text('#hero-badge-text')) == '103 샘플C · 카트 3번', page.inner_text('#hero-badge-text'))
    check('선택한 103 칸 강조(view) 6칸', page.locator('.sh-c.view button[data-no="103"]').count() == 6, page.locator('.sh-c.view').count())
    page.select_option('#wake-offset', '60')
    page.wait_for_timeout(200)
    check('기상 시간 1시간 전 → 06:12', norm(page.inner_text('#hero-wake')) == '06:12', page.inner_text('#hero-wake'))
    page.click('#clear-btn')
    page.wait_for_timeout(200)
    check('해제 → 선택 지우고 안내 문구로 복귀', page.is_hidden('#hero-card') and page.is_visible('#guide-line') and page.locator('.sh-c.view').count() == 0)
    no_overflow(page, '배치표(검색·선택)')
    page.screenshot(path=TMP + '/shot-v2-roster.png')

    # 새로고침 → 세션 코드로 자동 복원
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(350)
    check('새로고침 → 세션으로 자동 입장 (게이트 안 거침)', page.is_visible('#screen-roster') and page.is_hidden('#screen-gate'))
    check('새로고침 후 기상 시간 설정 유지(60분)', page.input_value('#wake-offset') == '60', page.input_value('#wake-offset'))
    page.fill('#search-input', '샘플C')
    page.wait_for_timeout(200)
    page.click('#search-hits .hit')
    page.wait_for_timeout(250)
    check('새로고침 후 샘플C 선택 → 기상 06:12 (60분 설정 유지)', norm(page.inner_text('#hero-wake')) == '06:12', page.inner_text('#hero-wake'))
    page.select_option('#wake-offset', '180')
    page.wait_for_timeout(150)
    check('기상 시간 3시간 전 → 04:12', norm(page.inner_text('#hero-wake')) == '04:12', page.inner_text('#hero-wake'))

    # 나가기
    page.click('#logout-btn')
    page.wait_for_timeout(250)
    check('나가기 → 게이트로 복귀', page.is_visible('#screen-gate') and page.is_hidden('#screen-roster'))
    check('나가기 → sessionStorage 세션 삭제', page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") is None)
    check('나가기 → 입장 코드 칸 비움 · 안내문 숨김', page.input_value('#entry-code') == '' and page.is_hidden('#gate-msg') and page.is_hidden('#role-row'))

    # ── D. 마스터 관리창 (게이트 '관리' → 마스터 코드 → 코드 변경) ─────────
    open_panel(page, '#gate-admin-btn')
    check('관리 클릭 → 마스터 관리창 열림', page.is_visible('#master-modal'))
    check('제목 = 마스터 관리', norm(page.inner_text('#master-title')) == '마스터 관리')
    check('1단계(잠김): 마스터 코드 입력 + 관리 모드 열기, 2단계 숨김',
          page.is_visible('#master-step1') and page.is_hidden('#master-step2') and
          norm(page.inner_text('label[for="master-code"]')) == '마스터 입장 코드' and norm(page.inner_text('#master-open-btn')) == '관리 모드 열기')
    check('마스터 코드 칸: type=password', page.get_attribute('#master-code', 'type') == 'password')
    no_overflow(page, '관리창(1단계)')

    page.fill('#master-code', 'WRONG-M')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('틀린 마스터 코드 거절', msg == '마스터 코드가 맞지 않아요.' and page.is_visible('#master-step1') and page.is_hidden('#master-step2'), msg)

    page.fill('#master-code', 'MASTER')
    page.click('#master-open-btn')
    page.wait_for_selector('#master-step2', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('맞는 마스터 코드 → 2단계 열림 (1단계 숨김)', page.is_visible('#master-step2') and page.is_hidden('#master-step1'))
    sec_titles = page.eval_on_selector_all('#master-step2 .m-sec-title', 'els => els.map(e => e.textContent.trim())')
    check('2단계 섹션: 일반 입장 코드 변경 · 마스터 입장 코드 변경', sec_titles == ['일반 입장 코드 변경', '마스터 입장 코드 변경'], sec_titles)
    sec_text = norm(page.inner_text('#master-step2'))
    check('안내: 저장 즉시 기존 코드는 무효가 됩니다.', '저장 즉시 기존 코드는 무효가 됩니다.' in sec_text)
    save_btns = page.eval_on_selector_all('#master-step2 .m-sec .m-btn', 'els => els.map(e => e.textContent.trim())')
    check('변경 저장 버튼 2개', save_btns == ['변경 저장', '변경 저장'], save_btns)
    check('버튼: 배치표 보기 · 닫기', page.is_visible('#master-view-btn') and norm(page.inner_text('#master-view-btn')) == '배치표 보기' and norm(page.inner_text('#master-close-btn')) == '닫기')
    no_overflow(page, '관리창(2단계 열림)')
    page.screenshot(path=TMP + '/shot-v2-master-panel-demo.png')

    # 새 일반 입장 코드 검증
    page.fill('#team-code-new', 'ab')
    page.click('#team-save-btn')
    msg = wait_msg(page, '#team-toast')
    check('새 일반 코드 4자 미만 → 입력 안내', '4~32자' in msg and not page.evaluate("document.getElementById('team-toast').classList.contains('ok')"), msg)

    page.fill('#team-code-new', 'NEWTEAM77')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    msg = norm(page.inner_text('#team-toast'))
    check('일반 입장 코드 변경 성공 토스트', '일반 입장 코드를 변경했어요' in msg, msg)
    check('저장 후 입력칸 비움', page.input_value('#team-code-new') == '')
    page.screenshot(path=TMP + '/shot-v2-master-panel-changed.png')

    page.click('#master-close-btn')
    page.wait_for_timeout(200)
    check('닫기 → 관리창 닫힘 · 게이트 유지', page.is_hidden('#master-modal') and page.is_visible('#screen-gate'))

    gate_code(page, 'DEMO')
    msg = wait_msg(page, '#gate-msg')
    check('기존 일반 코드(DEMO) 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'NEWTEAM77')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(250)
    check('새 일반 코드(NEWTEAM77)로 입장', page.is_visible('#screen-roster') and page.is_hidden('#role-badge') and page.is_hidden('#roster-admin-btn'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)

    # 마스터 코드 변경 + 같은 세션에서(재로그인 없이) 다음 저장 성공
    open_panel(page, '#gate-admin-btn')
    page.fill('#master-code', 'MASTER')
    page.click('#master-open-btn')
    page.wait_for_selector('#master-step2', state='visible', timeout=5000)
    page.fill('#master-code-new', 'BOSSMAN99')
    page.click('#master-save-btn')
    page.wait_for_function("document.getElementById('master-toast') && document.getElementById('master-toast').classList.contains('ok')", timeout=5000)
    msg = norm(page.inner_text('#master-toast'))
    check('마스터 입장 코드 변경 성공 토스트', '마스터 입장 코드를 변경했어요' in msg, msg)

    page.fill('#team-code-new', 'TEAM8888')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    msg = norm(page.inner_text('#team-toast'))
    check('마스터 코드 변경 직후 재로그인 없이 다음 저장 성공 (토큰 갱신)', '일반 입장 코드를 변경했어요' in msg, msg)
    page.click('#master-close-btn')
    page.wait_for_timeout(200)

    gate_code(page, 'NEWTEAM77')
    msg = wait_msg(page, '#gate-msg')
    check('그 전 일반 코드(NEWTEAM77) 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'TEAM8888')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('갱신된 일반 코드(TEAM8888)로 입장', page.is_visible('#screen-roster'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)

    # 이전 마스터 코드 거절 → 새 마스터 코드로 관리창 열기 → '배치표 보기'로 입장
    open_panel(page, '#gate-admin-btn')
    page.fill('#master-code', 'MASTER')
    page.click('#master-open-btn')
    msg = wait_msg(page, '#master-step1-msg')
    check('기존 마스터 코드(MASTER) 무효', msg == '마스터 코드가 맞지 않아요.', msg)
    page.fill('#master-code', 'BOSSMAN99')
    page.click('#master-open-btn')
    page.wait_for_selector('#master-step2', state='visible', timeout=5000)
    page.wait_for_timeout(150)
    page.click('#master-view-btn')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('관리창 [배치표 보기] → 마스터로 배치표 열림', page.is_hidden('#master-modal') and page.is_visible('#screen-roster'))
    check('마스터 입장: 마스터 모드 배지 + 헤더 관리 버튼', page.is_visible('#role-badge') and norm(page.inner_text('#role-badge')) == '마스터 모드' and page.is_visible('#roster-admin-btn'))
    sess_obj = json.loads(page.evaluate("sessionStorage.getItem('dongbusan_roster_session_v2')") or '{}')
    check('마스터 세션(sessionStorage): role master · code/masterCode = BOSSMAN99', sess_obj.get('role') == 'master' and sess_obj.get('code') == 'BOSSMAN99' and sess_obj.get('masterCode') == 'BOSSMAN99', sess_obj)
    no_overflow(page, '배치표(마스터 입장)')
    page.screenshot(path=TMP + '/shot-v2-roster-master.png')

    # 배치표 화면 헤더 '관리' → 바로 2단계(이미 인증됨) → 같은 세션에서 코드 변경
    open_panel(page, '#roster-admin-btn')
    check('헤더 관리 → 이미 열린 2단계 (1단계 숨김)', page.is_visible('#master-step2') and page.is_hidden('#master-step1'))
    check('배치표 화면에서 연 관리창: 배치표 보기 숨김 · 닫기만', page.is_hidden('#master-view-btn') and page.is_visible('#master-close-btn'))
    page.fill('#team-code-new', 'FINAL123')
    page.click('#team-save-btn')
    page.wait_for_function("document.getElementById('team-toast') && document.getElementById('team-toast').classList.contains('ok')", timeout=5000)
    check('마스터 세션에서 일반 코드 변경 성공', '일반 입장 코드를 변경했어요' in norm(page.inner_text('#team-toast')))
    page.click('#master-close-btn')
    page.wait_for_timeout(200)
    check('관리창 닫기 → 배치표 화면 유지', page.is_visible('#screen-roster') and page.is_hidden('#master-modal'))

    page.reload(wait_until='networkidle')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(300)
    check('마스터 세션 새로고침 → 마스터 모드 유지', page.is_visible('#role-badge') and page.is_visible('#roster-admin-btn'))

    page.click('#logout-btn')
    page.wait_for_timeout(200)
    gate_code(page, 'TEAM8888')
    msg = wait_msg(page, '#gate-msg')
    check('그 전 일반 코드(TEAM8888) 무효', msg == '입장 코드가 맞지 않아요.', msg)
    gate_code(page, 'FINAL123')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('최종 일반 코드(FINAL123)로 입장 (member)', page.is_visible('#screen-roster') and page.is_hidden('#role-badge'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)
    # 마스터 코드를 게이트 입장 코드로 직접 입력해도 마스터로 입장
    gate_code(page, 'BOSSMAN99')
    page.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    page.wait_for_timeout(200)
    check('게이트에 마스터 코드 입력 → 마스터로 입장', page.is_visible('#role-badge') and page.is_visible('#roster-admin-btn'))
    page.click('#logout-btn')
    page.wait_for_timeout(200)

    # ── E. 저장된 데모 코드 해시 확인 ──────────────────────────────────
    raw = page.evaluate("localStorage.getItem('dongbusan_roster_demo_codes_v2')")
    codes = json.loads(raw) if raw else {}
    check('localStorage 에 평문 코드(FINAL123/BOSSMAN99) 없음', ('FINAL123' not in (raw or '')) and ('BOSSMAN99' not in (raw or '')))
    t = codes.get('team') or {}
    m = codes.get('master') or {}
    expect_t = hashlib.sha256(('dongbusan-roster-demo-v2|' + t.get('salt', '') + '|FINAL123').encode('utf-8')).hexdigest()
    expect_m = hashlib.sha256(('dongbusan-roster-demo-v2|' + m.get('salt', '') + '|BOSSMAN99').encode('utf-8')).hexdigest()
    check('저장 해시 = SHA-256(salt + 최종 코드)', t.get('hash') == expect_t and m.get('hash') == expect_m)
    vec = page.evaluate("window.RosterAuth._sha256Hex('abc')")
    check('내장 SHA-256 테스트 벡터(abc)', vec == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad', vec)

    check('콘솔 오류 0건', len(console_errors) == 0, console_errors[:8])
    check('페이지 오류 0건', len(page_errors) == 0, page_errors[:5])
    check('로컬 요청 실패 0건', len(failed_reqs) == 0, failed_reqs[:5])
    ctx.close()

    # ── F. 다크 모드 게이트 스크린샷 · 넘침 확인 (새 컨텍스트) ──────────
    ctxd = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    pd = ctxd.new_page()
    errs_d = []
    pd.on('console', lambda m: errs_d.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    pd.on('pageerror', lambda e: errs_d.append('pageerror: ' + str(e)))
    pd.goto(BASE, wait_until='networkidle')
    pd.wait_for_timeout(300)
    bg = pd.evaluate("getComputedStyle(document.body).backgroundColor")
    check('다크 모드: 배경이 어두운 색으로 전환', bg in ('rgb(29, 19, 24)',), bg)
    no_overflow(pd, '게이트(다크)')
    pd.screenshot(path=TMP + '/shot-v2-gate-dark.png')
    pd.fill('#entry-code', 'DEMO')
    pd.click('#gate-submit')
    pd.wait_for_selector('#screen-roster', state='visible', timeout=5000)
    pd.wait_for_timeout(300)
    no_overflow(pd, '배치표(다크)')
    pd.screenshot(path=TMP + '/shot-v2-roster-dark.png')
    check('다크 모드 콘솔/페이지 오류 0건', len(errs_d) == 0, errs_d[:5])
    ctxd.close()

    # ── G. file:// 로도 동작하는지 ───────────────────────────────────
    ctx2 = browser.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p2 = ctx2.new_page()
    errs2 = []
    p2.on('console', lambda m: errs2.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    p2.on('pageerror', lambda e: errs2.append('pageerror: ' + str(e)))
    p2.goto('file://' + SITE + '/index.html', wait_until='load')
    p2.wait_for_timeout(400)
    ok_gate = p2.is_visible('#screen-gate') and p2.locator('#gate-form input').count() == 1
    p2.fill('#entry-code', 'DEMO')
    p2.click('#gate-submit')
    try:
        p2.wait_for_selector('#screen-roster', state='visible', timeout=5000)
        ok_roster = p2.is_visible('#screen-roster') and p2.locator('#chips .chip').count() == 3
    except Exception as e:
        ok_roster = False
        print('  file:// wait error:', str(e)[:120])
    check('file:// 열기 → 게이트 → DEMO 입장 동작', ok_gate and ok_roster)
    check('file:// 콘솔 오류 0건', len(errs2) == 0, errs2[:5])
    ctx2.close()
    browser.close()

httpd.shutdown()
passed = sum(1 for _, ok in results if ok)
failed = [n for n, ok in results if not ok]
print('\n==== TOTAL %d PASS / %d FAIL ====' % (passed, len(failed)))
for n in failed:
    print('FAILED:', n)
sys.exit(1 if failed else 0)
