/* 배치표참고용 · 로컬 샘플 체험 데이터 (SAMPLE_ROSTERS)
   - 실제 이름 · 전화번호 · 실제 배치표 0건
   - 가상 번호 101~105 (샘플A~샘플E)만 사용
   - 날짜 3일: 2026-12-22(화) · 2026-12-23(수) · 2026-12-24(목)
   - js/config.js 의 SUPABASE_URL / SUPABASE_ANON_KEY 가 비어 있을 때(로컬 체험 모드)만 화면에 쓰입니다. */
window.SAMPLE_ROSTERS = [
  {
    "date": "2026-12-22",
    "data": {
      "courses": [
        "Hill",
        "Lake",
        "Valley"
      ],
      "first_team": "07:12",
      "interval_min": 6,
      "session1": {
        "start": "07:12",
        "end": "08:06",
        "interval_min": 6
      },
      "session2": {
        "start": "10:24",
        "end": "12:24",
        "interval_min": 6,
        "skip": [
          "11:48"
        ]
      },
      "info": {
        "first_cart": "06:40",
        "first_team": "07:12",
        "starter": "07:00",
        "standby": "1명",
        "part1_teams": "30",
        "part2_teams": "10"
      },
      "entries": [
        {
          "order": 1,
          "time": "07:12",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 2,
          "time": "07:12",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 3,
          "time": "07:12",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 4,
          "time": "07:18",
          "course": "Hill",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 5,
          "time": "07:18",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 7,
          "time": "07:24",
          "course": "Hill",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 9,
          "time": "07:24",
          "course": "Valley",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 11,
          "time": "07:30",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 12,
          "time": "07:30",
          "course": "Valley",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 13,
          "time": "07:36",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 17,
          "time": "07:42",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 18,
          "time": "07:42",
          "course": "Valley",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 19,
          "time": "07:48",
          "course": "Hill",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 20,
          "time": "07:48",
          "course": "Lake",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 31,
          "time": "10:24",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 32,
          "time": "10:24",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 33,
          "time": "10:24",
          "course": "Valley",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 34,
          "time": "10:30",
          "course": "Hill",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 36,
          "time": "10:30",
          "course": "Valley",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 38,
          "time": "10:36",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 40,
          "time": "10:42",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 42,
          "time": "10:42",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 44,
          "time": "10:48",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 45,
          "time": "10:48",
          "course": "Valley",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        }
      ],
      "notes": [
        "샘플 체험용 가상 배치표예요. 실제 캐디 이름·번호·배치와 무관해요."
      ]
    }
  },
  {
    "date": "2026-12-23",
    "data": {
      "courses": [
        "Hill",
        "Lake",
        "Valley"
      ],
      "first_team": "07:12",
      "interval_min": 6,
      "session1": {
        "start": "07:12",
        "end": "08:06",
        "interval_min": 6
      },
      "session2": {
        "start": "10:24",
        "end": "12:24",
        "interval_min": 6,
        "skip": [
          "11:48"
        ]
      },
      "info": {
        "first_cart": "06:35",
        "first_team": "07:12",
        "starter": "06:55",
        "standby": "2명",
        "part1_teams": "30",
        "part2_teams": "12"
      },
      "entries": [
        {
          "order": 1,
          "time": "07:12",
          "course": "Hill",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 2,
          "time": "07:12",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 3,
          "time": "07:12",
          "course": "Valley",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 4,
          "time": "07:18",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 5,
          "time": "07:18",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 7,
          "time": "07:24",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 8,
          "time": "07:24",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 9,
          "time": "07:24",
          "course": "Valley",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 10,
          "time": "07:30",
          "course": "Hill",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 11,
          "time": "07:30",
          "course": "Lake",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 13,
          "time": "07:36",
          "course": "Hill",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 14,
          "time": "07:36",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 15,
          "time": "07:36",
          "course": "Valley",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 17,
          "time": "07:42",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 18,
          "time": "07:42",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 31,
          "time": "10:24",
          "course": "Hill",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 32,
          "time": "10:24",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 33,
          "time": "10:24",
          "course": "Valley",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 34,
          "time": "10:30",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 35,
          "time": "10:30",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 36,
          "time": "10:30",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 37,
          "time": "10:36",
          "course": "Hill",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 39,
          "time": "10:36",
          "course": "Valley",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 41,
          "time": "10:42",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 42,
          "time": "10:42",
          "course": "Valley",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 43,
          "time": "10:48",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 44,
          "time": "10:48",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        }
      ],
      "notes": [
        "샘플 체험용 가상 배치표예요. 실제 캐디 이름·번호·배치와 무관해요."
      ]
    }
  },
  {
    "date": "2026-12-24",
    "data": {
      "courses": [
        "Hill",
        "Lake",
        "Valley"
      ],
      "first_team": "07:12",
      "interval_min": 6,
      "session1": {
        "start": "07:12",
        "end": "08:06",
        "interval_min": 6
      },
      "session2": {
        "start": "10:24",
        "end": "12:24",
        "interval_min": 6,
        "skip": [
          "11:48"
        ]
      },
      "info": {
        "first_cart": "06:30",
        "first_team": "07:12",
        "starter": "06:50",
        "standby": "2명",
        "part1_teams": "30",
        "part2_teams": "12"
      },
      "entries": [
        {
          "order": 1,
          "time": "07:12",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 2,
          "time": "07:12",
          "course": "Lake",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 3,
          "time": "07:12",
          "course": "Valley",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 4,
          "time": "07:18",
          "course": "Hill",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 5,
          "time": "07:18",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 7,
          "time": "07:24",
          "course": "Hill",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 9,
          "time": "07:24",
          "course": "Valley",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 10,
          "time": "07:30",
          "course": "Hill",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 11,
          "time": "07:30",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 12,
          "time": "07:30",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 14,
          "time": "07:36",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 15,
          "time": "07:36",
          "course": "Valley",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 16,
          "time": "07:42",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 17,
          "time": "07:42",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 20,
          "time": "07:48",
          "course": "Lake",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 31,
          "time": "10:24",
          "course": "Hill",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 32,
          "time": "10:24",
          "course": "Lake",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 33,
          "time": "10:24",
          "course": "Valley",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 34,
          "time": "10:30",
          "course": "Hill",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 35,
          "time": "10:30",
          "course": "Lake",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 36,
          "time": "10:30",
          "course": "Valley",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 37,
          "time": "10:36",
          "course": "Hill",
          "caddy": {
            "no": "104",
            "name": "샘플D",
            "cart": "4"
          }
        },
        {
          "order": 39,
          "time": "10:36",
          "course": "Valley",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        },
        {
          "order": 41,
          "time": "10:42",
          "course": "Lake",
          "caddy": {
            "no": "105",
            "name": "샘플E",
            "cart": "5"
          }
        },
        {
          "order": 42,
          "time": "10:42",
          "course": "Valley",
          "caddy": {
            "no": "101",
            "name": "샘플A",
            "cart": "1"
          }
        },
        {
          "order": 43,
          "time": "10:48",
          "course": "Hill",
          "caddy": {
            "no": "103",
            "name": "샘플C",
            "cart": "3"
          }
        },
        {
          "order": 44,
          "time": "10:48",
          "course": "Lake",
          "caddy": {
            "no": "102",
            "name": "샘플B",
            "cart": "2"
          }
        }
      ],
      "notes": [
        "샘플 체험용 가상 배치표예요. 실제 캐디 이름·번호·배치와 무관해요."
      ]
    }
  }
];
