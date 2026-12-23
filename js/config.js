/* ══════════════════════════════════════════════════════════════════════
   배치표참고용 · 설정 (js/config.js)
   - SUPABASE_URL / SUPABASE_ANON_KEY 를 비워 두면 '로컬 샘플 체험 모드'로 동작합니다.
   - Supabase 프로젝트를 연결하려면 두 값을 채우고,
     documents/dongbusan-roster-setup.sql 을 Supabase SQL Editor 에서 한 번 실행하세요.
   - anon key 는 공개돼도 되는 key 입니다. (데이터 보호는 SQL 의 RLS + RPC 가 맡습니다)
   ══════════════════════════════════════════════════════════════════════ */
window.ROSTER_CONFIG = {
  /* Supabase 프로젝트 설정 → API 에서 복사 (둘 다 채워야 실서비스 RPC 모드로 전환) */
  SUPABASE_URL: 'https://sluupjpyaacppgukrkpu.supabase.co',
  SUPABASE_ANON_KEY: 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv', // publishable(anon) 공개 키 — 보호는 RLS + RPC

  /* ── 아래는 로컬 샘플 체험 모드에서만 쓰는 값 ── */
  DEMO_TEAM_CODE: 'DEMO', // 샘플 체험용 팀 입장 코드 (실서비스에는 절대 쓰지 마세요)
  DEMO_CADDY_MIN: 101,    // 샘플 체험에서 등록할 수 있는 가상 번호 범위
  DEMO_CADDY_MAX: 105
};
