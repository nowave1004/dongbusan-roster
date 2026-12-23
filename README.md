# 배치표참고용 (동부산 캐디 배치표) · v2 초간단 2코드

- **라이브 주소**: https://nowave1004.github.io/dongbusan-roster/ (GitHub Pages · `gh-pages` 브랜치, `main` 과 동일)
- **저장소**: https://github.com/nowave1004/dongbusan-roster (public, `noindex,nofollow` 로 검색 노출 차단)
- 현재 `js/config.js` 는 Supabase 실서비스 프로젝트(`sluupjpyaacppgukrkpu`)에 연결되어 있습니다. (publishable 키만 포함 · 보호는 RLS + RPC)
- 이쁜공주 님(`@leeppeungongju7`) 측이 만든 미니앱 `동부산배치표`의 화면·로직(`index.html`)을 바탕으로 만든 웹 버전입니다.
- 실제 이름·전화번호·실제 배치표 **0건** (로컬 체험 데이터는 가상 번호 `101`~`105`, 가상 이름 `샘플A`~`샘플E`만 사용)
- 다른 프로젝트(`naruteo`, `js-todo`, `lvupbc-locker`, `one-cut`)와는 완전히 분리된 폴더

## v2 구조 — 초간단 2코드 + 마스터 관리창

| 화면 | 내용 |
| --- | --- |
| **게이트** | `입장 코드` 1칸(눈 아이콘 보기/숨기기 · `enterkeyhint="go"`) + `입장하기` 버튼. 로그인/처음 등록 탭·캐디 번호·PIN 없음. 하단에 조용한 `관리` 버튼과 `우리 동네 알짜 정보 · 나·루터(나루TR) ↗` 링크 |
| **입장** | `roster_enter_with_code(p_code)` 한 번으로 확인. 일반 입장 코드면 `role: 'member'`, 마스터 입장 코드면 `role: 'master'` — 둘 다 같은 배치표(`days`)를 받습니다 |
| **마스터 관리창** | 게이트의 `관리`(또는 마스터로 입장한 배치표 화면의 `관리`) → ① `마스터 입장 코드` 확인(`roster_master_verify`) → ② `일반 입장 코드 변경` / `마스터 입장 코드 변경`(`roster_master_update_codes`). 마스터 코드를 바꾸면 같은 세션의 토큰도 새 코드로 갱신되어 재로그인 없이 다음 저장·새로고침이 됩니다. `배치표 보기`(게이트에서 열었을 때) · `닫기` |
| **배치표** | 날짜 칩 · 이름/번호 검색 → 선택한 캐디의 자리·티오프·기상 시간 강조(기상 시간 설정은 `localStorage` 에 저장) · 원본 사진 라이트박스 |

### 입장 코드 · 세션

- 입장 시 입력한 코드는 **`sessionStorage`**(`dongbusan_roster_session_v2`)에만 둡니다 — 탭을 닫거나 `나가기` 하면 사라집니다. `localStorage` 에는 코드를 남기지 않습니다.
- 세션 모양: `{ role: 'member'|'master', code, masterCode, demo }` (마스터일 때 `code`·`masterCode` 모두 마스터 코드)
- v2 SQL 을 아직 실행하지 않은 서버(PostgREST `PGRST202` · HTTP 404)에서는 앱이 죽지 않고
  `서버 코드 기능 업데이트 대기 중입니다. 관리자가 SQL 설정을 마치면 바로 이용할 수 있어요.` 안내를 보여 줍니다.

## 파일

| 경로 | 설명 |
| --- | --- |
| `index.html` | 화면 전체 (원본 배치표 UI + 입장 코드 게이트 + 마스터 관리창 + 나루TR 푸터, 인라인 CSS/JS) |
| `js/config.js` | Supabase 연결 슬롯(`SUPABASE_URL`, `SUPABASE_ANON_KEY`) · 로컬 체험 기본 코드(`DEMO_TEAM_CODE`, `DEMO_MASTER_CODE`) |
| `js/sample-data.js` | 로컬 샘플 체험 데이터 `SAMPLE_ROSTERS` (2026-12-22 ~ 2026-12-24, 가상 번호 101~105) |
| `js/auth.js` | v2 인증 — `enterWithCode` / `masterVerify` / `masterUpdateCodes` / `session` (로컬 체험 = salt+SHA-256 해시, 연결 = Supabase RPC, `PGRST202` 감지) |
| `tests/verify_local.py` | Playwright 360×800 검증 (로컬 샘플 체험 모드) |
| `tests/verify_live_mock.py` | Supabase 연결 모드 검증 (RPC 응답을 Playwright route 로 흉내, 실제 Supabase 호출 0건) |
| `tests/verify_live_online.py` | 실서비스 라이브(GitHub Pages) 360×800 검증 (라이트·다크, 실제 RPC 대기 안내) |
| `documents/dongbusan-roster-setup.sql` | 1단계 Supabase SQL (기존 테이블 `roster_settings`·`roster_members`·`roster_days` · 기존 RPC) — 워크스페이스 `documents/` 에 있음 |
| `documents/dongbusan-roster-v2-codes.sql` | 2단계 **증분** SQL — `master_code_hash` 칸 + v2 RPC 4개 추가 (기존 테이블·함수·데이터 유지) |

## Supabase 적용 순서 (실서비스)

1. (이미 완료) `documents/dongbusan-roster-setup.sql` 실행 — `roster_*` 테이블·기존 RPC
2. **`documents/dongbusan-roster-v2-codes.sql` 실행** (SQL Editor 에 전체 붙여넣기 → Run · 여러 번 실행해도 안전)
3. SQL Editor 에서 마스터 입장 코드 1회 설정 (4~32자 · 추측하기 어려운 8자 이상 권장):
   ```sql
   select public.roster_admin_set_master_code('원하는마스터코드');
   ```
4. 일반 입장 코드는 기존 `team_code_hash` 를 그대로 씁니다(아직 없으면 1회 설정):
   ```sql
   select public.roster_admin_set_team_code('우리팀-새코드');
   ```
5. 그 뒤부터는 앱 하단 `관리` → 마스터 코드로 들어가 `일반 입장 코드 변경` / `마스터 입장 코드 변경` 을 앱 안에서 바로 할 수 있습니다. 저장 즉시 기존 코드는 무효가 됩니다.

### v2 SQL 이 더하는 것 (기존은 그대로)

- `roster_settings.master_code_hash text` 칸 (`add column if not exists`)
- `roster_admin_set_master_code(p_new_master_code text)` — SQL Editor 전용(anon/authenticated 실행 권한 회수), `crypt(..., gen_salt('bf', 10))`
- `roster_enter_with_code(p_code text)` — anon 호출 가능. 일반 코드 → `{ ok:true, role:'member', days }`, 마스터 코드 → `{ ok:true, role:'master', days }`, 미설정 → `not_configured`, 불일치 → `bad_code`. `days` 는 기존 `roster_get_days` 와 같은 모양·같은 범위(최근 7일 전부터)
- `roster_master_verify(p_master_code text)` — `{ ok:true }` / `master_not_configured` / `bad_master_code`
- `roster_master_update_codes(p_master_code text, p_new_team_code text default null, p_new_master_code text default null)` — 현재 마스터 코드 확인 후 일반/마스터 코드 변경. `{ ok:true, updated_team, updated_master, message }`. 새 코드는 trim 후 4~32자, 둘 다 비면 거절, 일반·마스터가 같은 문자열이면 거절

## 로컬 미리보기 · 로컬 샘플 체험 모드

```bash
cd work/dongbusan-roster
python3 -m http.server 8000
# 브라우저에서 http://127.0.0.1:8000/  (file:// 로 index.html 을 바로 열어도 동작)
```

`js/config.js` 의 `SUPABASE_URL` · `SUPABASE_ANON_KEY` 를 비우면 **로컬 샘플 체험 모드**가 됩니다.
(검증 스크립트들은 임시 복사본에서 키를 비우거나 mock 주소로 바꿔 실행하므로 실제 Supabase 를 건드리지 않습니다.)

- 일반 입장 코드 **`DEMO`**, 마스터 입장 코드 **`MASTER`** (최초 사용 시 salt+SHA-256 해시로 `localStorage` 에 저장)
- `DEMO` 로 입장 → 샘플 배치표 3일(2026-12-22 · 23 · 24) → 이름 `샘플C` 검색 → 선택 → 자리·티오프·기상 시간 강조
- 하단 `관리` → `MASTER` 로 관리창 열기 → 일반/마스터 코드 변경 (저장 즉시 기존 코드 무효)
- `MASTER` 를 게이트에 직접 넣으면 마스터로 입장 → `마스터 모드` 배지 · 헤더 `관리` 버튼

### 저장소 키

| 키 | 위치 | 내용 |
| --- | --- | --- |
| `dongbusan_roster_session_v2` | sessionStorage | 입장 세션 `{ role, code, masterCode, demo }` — 탭 닫으면/`나가기` 하면 사라짐 |
| `dongbusan_roster_demo_codes_v2` | localStorage (로컬 체험 모드만) | 가상 코드 해시 `{ team:{salt,hash}, master:{salt,hash} }` — 평문 코드 없음 |
| `dongbusan_wake_offset_min` | localStorage | 기상 시간 오프셋(60~240분) 설정 |
| `roster_YYYY-MM-DD` | localStorage (로컬 체험 모드만) | 개발용 배치표 JSON 이 있으면 `SAMPLE_ROSTERS` 보다 우선 표시 |

## 데이터 보호

- `roster_settings` / `roster_members` / `roster_days` 모두 **RLS 켜짐 + 정책 없음 + anon 테이블 권한 회수** → 직접 SELECT/INSERT 불가
- 코드 검증은 전부 `SECURITY DEFINER` 함수 안에서 bcrypt(`crypt`/`gen_salt('bf', 10)`)로만 — 평문 코드는 어디에도 저장하지 않음
- `roster_admin_set_master_code` 는 SQL Editor(postgres) 전용 — anon/authenticated 실행 권한 없음
- 배치표 JSON 은 입장 코드 검증을 통과한 `roster_enter_with_code` 응답으로만 내려옵니다
- 코드는 4~32자. 추측하기 어려운 8자 이상을 권장하고, 바뀌면 즉시 기존 코드가 무효가 됩니다

## 검증 실행

```bash
# 이 환경은 Chromium 시스템 라이브러리를 /workspace/tmp-libs/libs 에서 불러옵니다
LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tests/verify_local.py        # 로컬 샘플 체험 모드
LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tests/verify_live_mock.py   # 연결 모드 (mock RPC)
LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tests/verify_live_online.py # 실서비스 라이브
```
