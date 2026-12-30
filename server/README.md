# server: 분석 서버

영상을 받아 인식과 엔진을 차례로 부르고, 카드를 폰에 보냅니다. 지금은 서버가 켜졌는지 확인하는 `/api/health`만 있습니다.

| 위치 | 넣을 것 |
|---|---|
| `src/server/main.py` | 서버 시작점 |
| `src/server/` | API, 영상 입력, 경기 상태, 저장, 클립 ([04 문서](../docs/design/04-detailed-class-data.md) 4.3절, 제안) |
| `tests/` | 서버 시험 |

저장소 맨 위에서 실행합니다.

```powershell
.venv\Scripts\python -m uvicorn server.main:app --reload
```

브라우저에서 <http://127.0.0.1:8000/api/health>를 열어 `{"status":"ok"}`가 나오면 됩니다.

- API 주소와 JSON 모양은 [02 문서](../docs/design/02-requirements.md) 2.4절을 따릅니다.
- 폰과 주고받는 데이터는 Pydantic으로 정의합니다 (D58).
