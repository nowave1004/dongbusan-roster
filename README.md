# 배치표참고용 (동부산 캐디 배치표) · 웹 시제품

- **라이브 주소**: https://nowave1004.github.io/dongbusan-roster/ (GitHub Pages · `gh-pages` 브랜치, `main` 과 동일)
- **저장소**: https://github.com/nowave1004/dongbusan-roster (public, `noindex,nofollow` 로 검색 노출 차단)
- 현재 `js/config.js` 는 Supabase 실서비스 프로젝트(`sluupjpyaacppgukrkpu`)에 연결되어 있습니다. (publishable 키만 포함 · 보호는 RLS + RPC)

이쁜공주 님(`@leeppeungongju7`) 측이 만든 미니앱 `동부산배치표`의 화면·로직(`index.html`)을 바탕으로
**캐디 번호 + 개인 PIN 로그인 / 처음 등록(팀 입장 코드)** 게이트를 붙이고, **Supabase 실서비스 연결 슬롯**을 넣은 로컬 웹 시제품입니다.

- 실제 이름·전화번호·실제 배치표 **0건** (가상 번호 `101`~`105`, 가상 이름 `샘플A`~`샘플E`만 사용)
- `<meta name="robots" content="noindex, nofollow">` 로 검색 노출 차단
- 다른 프로젝트(`naruteo`, `js-todo`, `lvupbc-locker`, `one-cut`)와는 완전히 분리된 폴더

## 파일

| 경로 | 설명 |
| --- | --- |
| `index.html` | 화면 전체 (원본 배치표 UI 유지 + 입장 게이트 + 로그아웃 + 나루TR 푸터) |
| `js/config.js` | Supabase 연결 슬롯 (`SUPABASE_URL`, `SUPABASE_ANON_KEY`) · 샘플 체험 모드 설정 |
| `js/sample-data.js` | 로컬 샘플 체험 데이터 `SAMPLE_ROSTERS` (2026-12-22 ~ 2026-12-24, 가상 번호 101~105) |
| `js/auth.js` | 로그인 / 처음 등록 / 배치표 조회 (로컬 체험 모드 = localStorage 가상 계정, 연결 모드 = Supabase RPC) |
| `tests/verify_local.py` | Playwright 360×800 검증 스크립트 (로컬 샘플 체험 모드, 74개 항목) |
| `tests/verify_live_mock.py` | Supabase 연결 모드 검증 (RPC 응답을 가짜로 흉내, 실제 Supabase 호출 0건, 32개 항목) |
| `documents/dongbusan-roster-setup.sql` | Supabase SQL (워크스페이스 `documents/` 에 있음) |

## 로컬 미리보기

```bash
cd work/dongbusan-roster
python3 -m http.server 8000
# 브라우저에서 http://127.0.0.1:8000/  (file:// 로 index.html 을 바로 열어도 동작)
```

### 샘플 체험 모드 (config 의 SUPABASE_URL · SUPABASE_ANON_KEY 가 비어 있을 때 — 현재 config 는 실서비스 연결됨)

> 검증 스크립트(`tests/verify_local.py`, `tests/verify_live_mock.py`)는 임시 복사본에서 config 값을 비우거나 mock 주소로 바꿔 실행하므로
> 실제 Supabase 를 건드리지 않습니다.

- 게이트 화면 → **처음 등록** 탭 → `캐디 번호 101` + `PIN 1234` + `팀 입장 코드 DEMO` → **등록하고 시작**
- 등록하면 바로 배치표 화면이 열리고 `내 번호 101번` 과 101번 자리(키 색) · 히어로 카드(티오프·기상 시간)가 강조됩니다.
- 샘플 체험 모드에서는 **가상 번호 101~105** 만 등록할 수 있고, 팀 입장 코드는 `DEMO` 입니다.
- 샘플 데이터는 `2026-12-22(화) · 2026-12-23(수) · 2026-12-24(목)` 3일치, Hill / Lake / Valley 시간표가 들어 있습니다.
  기본 선택 날짜는 가장 늦은 `12/24 (목)` 이고, 101번은 `07:12 Hill` 입니다.
- 로그인 상태는 탭을 닫을 때까지(`sessionStorage`) 유지되고, 새로고침해도 `내 번호`와 기상 시간 설정(`localStorage`)이 남습니다.
- 로그아웃하면 게이트 화면으로 돌아갑니다. 다시 로그인할 때 틀린 PIN 은 거절되고 맞는 PIN 으로 들어갑니다.

### 저장소 키 (로컬 체험 모드)

| 키 | 위치 | 내용 |
| --- | --- | --- |
| `dongbusan_roster_demo_accounts_v1` | localStorage | 가상 계정 `{ "101": { salt, hash, role, createdAt } }` — PIN 은 salt + SHA-256 해시만 |
| `dongbusan_roster_session_v1` | sessionStorage | 로그인 세션 `{ caddyNo, role, demo }` (탭 닫으면 사라짐) |
| `dongbusan_my_caddy_num` | localStorage | 마지막 로그인 `내 번호` |
| `dongbusan_wake_offset_min` | localStorage | 기상 시간 오프셋(60~240분) |

## Supabase 실서비스 연결

1. Supabase 대시보드(SQL Editor)에서 `documents/dongbusan-roster-setup.sql` 전체를 실행
2. SQL Editor 에서 ① 팀 입장 코드 설정(필수, 1회) · ② 관리자 키 설정(선택)
   ```sql
   select public.roster_admin_set_team_code('우리팀-새코드');
   select public.roster_admin_set_admin_key('길고-어려운-관리자-키');
   ```
   ※ 로컬 체험 모드의 `DEMO` 는 연습용이며 실서비스 팀 코드로 쓰지 않습니다. SQL 파일에는 평문 비밀이 없습니다.
3. `js/config.js` 에 `SUPABASE_URL` · `SUPABASE_ANON_KEY` 입력 → 화면이 자동으로 RPC 모드로 전환됩니다. **(현재 값 입력 완료·라이브 배포됨)**
   - 샘플 배지(`샘플 체험 데이터 · 실제 이름 0건`)는 이때 숨겨집니다.
   - `처음 등록` 탭 안내 문구도 `팀 입장 코드는 운영자(관리자)에게 받아서 입력해 주세요.` 로 바뀝니다.
4. 배치표 JSON 은 관리자 키로 `roster_admin_put_day` RPC 를 호출해 올립니다.
   (`roster_date`, `payload` = `js/sample-data.js` 의 각 날짜 `data` 와 같은 모양의 화면용 JSON, `sheet_url` = 원본 배치표 사진 주소)
5. 데이터 보호
   - `roster_settings` / `roster_members` / `roster_days` 모두 **RLS 켜짐 + 정책 없음 + anon 테이블 권한 회수** → 직접 SELECT/INSERT 불가
   - `roster_register` · `roster_login` · `roster_get_days` 는 `SECURITY DEFINER` 안에서 bcrypt(`crypt`/`gen_salt('bf')`)로만 검증
   - PIN 5회 연속 실패 시 5분 잠금
   - 배치표 JSON 은 PIN 검증을 통과한 `roster_get_days` 응답으로만 내려옵니다.

### 참고 · 한계

- 로컬 체험 모드의 PIN 해시(SHA-256 + salt)는 체험용입니다. 진짜 문은 Supabase SQL 의 서버 검증이 맡습니다.
- 4~6자리 숫자 PIN 은 그 자체로는 약합니다. SQL 에 5회/5분 잠금을 넣었지만, 필요하면 PIN 자리 수를 늘리거나 팀 코드를 주기적으로 바꾸는 편이 좋습니다.
- 연결 모드의 로그인 세션은 탭 단위 `sessionStorage` 에만 두고(PIN 은 `roster_get_days` 호출용), 탭을 닫으면 사라집니다.
- 로컬 체험 모드에서는 `localStorage` 에 개발용 `roster_YYYY-MM-DD` JSON 을 넣어 두면 `SAMPLE_ROSTERS` 보다 우선 표시됩니다.

## 검증 실행

```bash
# 이 환경은 Chromium 시스템 라이브러리를 /workspace/tmp-libs/libs 에서 불러옵니다
LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tests/verify_local.py     # 74 PASS / 0 FAIL
LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tests/verify_live_mock.py # 32 PASS / 0 FAIL
```
