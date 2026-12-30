# engine: 판정 엔진

타구 기록을 받아 카드 내용을 만드는 순수 Python 모듈입니다. 아직 판정 코드는 없습니다.

| 위치 | 넣을 것 |
|---|---|
| `src/engine/` | 단계마다 함수 하나. 이름과 입력, 출력은 [04 문서](../docs/design/04-detailed-class-data.md) 4.3절 (제안) |
| `tests/` | 엔진 시험. 지금은 금지된 모듈을 불러오지 않는지 검사함 |
| `tests/fixtures/` | 시험용 작은 예시 파일. `.npz`는 이 아래에 있어야 저장소에 올라감 |

- 서버, 인식, DB, FastAPI, Pydantic, GPU 라이브러리를 불러오지 않습니다 (D40·D58).
- 엔진 안의 데이터는 dataclass로 만들고, 기준값은 `config` 하나로 받습니다 (D57·D58).
