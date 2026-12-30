# 4. 상세설계 — 클래스와 데이터 모델

> 상태: **뼈대 초안 (2026-12-24)**. 엔티티와 관계는 decisions(D8~D38)에서 옮겼고, 필드·타입·클래스는 제안이다. W0에 B 트랙(데이터 모델)·C 트랙(클래스·API)이 완성한다.
> 표기: **확정(D번호)** / **(제안)** / ☐ = 팀이 정할 것.

## 4.1 주요 엔티티와 관계

| 엔티티 | 설명 | 관계 | 근거 |
|---|---|---|---|
| 경기 MATCH | 한 번의 연습 경기 (15점 3게임제) | 경기 1 : N 세트 | D15 |
| 세트 GAME_SET | 경기 안의 한 게임 | 세트 1 : N 촬영 구간, 1 : N 카드 (다시 계산할 때마다 하나씩, 제안) | D13·D73 |
| 촬영 구간 CAPTURE_SEGMENT | 녹화를 시작해서 멈출 때까지. 코트 좌표, '나'의 위치, 원본 영상은 구간마다 | 구간 1 : N 랠리 | D51·D52·D53 |
| 연결 끊김 CONNECTION_GAP | 촬영 구간 안에서 영상이 오지 않은 시간 | N : 1 촬영 구간 | D69 |
| 랠리 RALLY | 서브부터 셔틀이 떨어질 때까지 | 랠리 1 : N 타구, 1 : 0..1 전환점, 1 : N 승패 수정 | D38·D48 |
| 타구 SHOT | 한 번 친 것. near/far 기준 | — | D9·D21·D32·D53 |
| 전환점 TURNING_POINT | 실점 랠리에서 주도권이 마지막으로 넘어간 직전 내 샷. 상대가 공격이 아닌 샷으로 바로 득점했으면 그 직전 내 샷 | 전환점 N : 1 타구 | D19·D20·D49·D65 |
| 카드 CARD | 세트 종료 후 만든 세트 카드. 화면에는 `revision`이 가장 큰 것을 보여 준다 (제안) | 카드 1 : 2 카드 블록 | D8·D25 |
| 카드 블록 CARD_BLOCK | 블록 1(내 쪽) / 블록 2(상대 쪽). 패턴·행동·표본 수 또는 판단 보류 | 블록 1 : N 근거 랠리, 1 : N 동의하지 않아요 | D8·D10·D27·D50 |
| 근거 랠리 EVIDENCE | 블록의 근거 랠리와 클립. 근거 랠리는 모두 남기고, 클립은 최근 3개까지만 있다 | N : 1 랠리 | D37·D67 |
| 동의하지 않아요 DISAGREEMENT | 사용자 반응과 이유 | — | D10 |
| 승패 수정 WINNER_EDIT | 사용자가 고친 기록 | — | Must 승패 고치기 |
| 행동 표 (DB 밖 JSON 파일) | 패턴 → 쉬운 설명 → 대비/공략 행동 + 출처 (경기와 무관한 기준 데이터) | 블록의 `pattern_key`로 찾음 | D6·D8·D56, A9 |

## 4.2 ERD (초안)

```mermaid
erDiagram
    MATCH ||--o{ GAME_SET : has
    GAME_SET ||--o{ CAPTURE_SEGMENT : has
    CAPTURE_SEGMENT ||--o{ RALLY : has
    CAPTURE_SEGMENT ||--o{ CONNECTION_GAP : has
    GAME_SET ||--o{ CARD : produces
    RALLY ||--o{ SHOT : has
    RALLY ||--o| TURNING_POINT : has
    SHOT ||--o{ TURNING_POINT : "is"
    RALLY ||--o{ WINNER_EDIT : has
    CARD ||--|{ CARD_BLOCK : has
    CARD_BLOCK ||--o{ EVIDENCE : cites
    RALLY ||--o{ EVIDENCE : "cited by"
    CARD_BLOCK ||--o{ DISAGREEMENT : receives

    MATCH {
        int id PK
        datetime started_at
        string access_key "경기 접근 열쇠, 02의 2.4절 (제안)"
        datetime ended_at "원본 24시간 삭제의 기준 (D51)"
        string format "15점 3게임제 (D15)"
    }
    GAME_SET {
        int id PK
        int match_id FK
        int set_no
        int my_score "나/상대로 바꿔 계산 (D53)"
        int opp_score
        bool score_uncertain "끊긴 적이 있어 점수가 불확실 (D69)"
        string status "준비/촬영중/교대중/분석중/다시 계산중/완료/실패 (D52, 준비·다시 계산중·실패는 제안)"
    }
    CAPTURE_SEGMENT {
        int id PK
        int set_id FK
        int seq "세트 안 순서"
        json court_corners "네 모서리 (영상 좌표)"
        json homography "3x3"
        string my_side "near/far, 보통 near (D53)"
        datetime started_at "이 시각이 0 ms"
        int duration_ms
        string video_path "원본 영상 (D51)"
        datetime video_deleted_at "원본과 인식 결과 파일을 삭제한 시각 (D51·D63)"
    }
    CONNECTION_GAP {
        int id PK
        int segment_id FK
        int start_ms "구간 시작 기준 (D53·D69)"
        int end_ms "다시 이어지지 않았으면 비움"
    }
    RALLY {
        int id PK
        int segment_id FK
        int rally_no "세트 안 번호"
        string server_side "near/far"
        string winner_side "near/far, 이 랠리의 구간 기준. user_winner가 있으면 거기서 계산"
        string winner_source "auto/user_last/user_edit (D38)"
        string user_winner "me/opp, 사용자가 고른 승자. 없으면 비움 (D61)"
        float server_confidence "서버 판정 확신도 (D48·D61)"
        string server_box "right/left, 서버가 선 코트 (D48·D61)"
        bool winner_uncertain "다음 서버가 불확실 (D48), 바로 뒤에 끊김 (D69)"
        string position_check "ok/fail/unknown (D48)"
        int start_ms "구간 시작 기준 (D53)"
        int end_ms
        bool cut_by_gap "끊긴 시간과 겹침 (D69)"
        bool excluded "D24·D48·D66·D69"
        string exclude_reason
        bool is_serve_receive "서브·리시브 (D22·D55)"
        bool is_short "짧은 랠리 (D22·D55)"
        bool is_own_error "진 쪽이 마지막으로 치고 잃은 자책 범실 (D20·D49·D55·D65)"
    }
    SHOT {
        int id PK
        int rally_id FK
        int seq
        string side "near/far (D53)"
        int t_ms "구간 시작 기준 (D53)"
        float court_x
        float court_y
        float hit_height "타점 높이, 친 선수 키 비율 (D71)"
        string shuttle_dir "up/down, 친 뒤 화면에서의 셔틀 방향 (D61·D71)"
        float shuttle_speed "친 뒤 화면 속도, 초당 키 비율 (D61·D71)"
        string shot_type "묶음 수 ☐ (D27·D59)"
        string state "attack/neutral/defense/uncertain (D21)"
        float confidence
        bool interpolated "비터비로 채운 타구 (D32)"
    }
    TURNING_POINT {
        int id PK
        int rally_id FK
        int shot_id FK "전환점 = 진 쪽의 샷 (D19·D49·D65)"
        string lost_side "near/far, 랠리를 잃은 쪽 (D23)"
        string loss_type "득점타/강요된 범실 (D20)"
        string prev_opp_shot_group "패턴 속성 (D27)"
        string my_hit_zone "패턴 속성 (D27)"
    }
    CARD {
        int id PK
        int set_id FK
        datetime created_at
        int revision "세트 안 카드 번호, 다시 계산할 때마다 +1 (D73, 제안)"
        int elapsed_ms "D25 측정"
        int excluded_rallies "D24·D69"
        int gap_count "끊긴 횟수 (D69)"
    }
    CARD_BLOCK {
        int id PK
        int card_id FK
        string block_side "mine/opp"
        bool on_hold "판단 보류 (D10)"
        string pattern_key
        int occurrences "그 상황이 나온 랠리 수 (D50)"
        int losses "그중 전환점이 되어 잃은 랠리 수 (D50)"
        string plain_text "보여 준 쉬운 설명 그대로 (D56)"
        string action_text "보여 준 행동 그대로 (D56)"
        string action_source "그 행동의 출처 (A9·D56)"
    }
    EVIDENCE {
        int id PK
        int block_id FK
        int rally_id FK
        string clip_path "D37·D67. 클립이 없으면 비움"
    }
    DISAGREEMENT {
        int id PK
        int block_id FK
        string reason "wrong_scene/luck (D10)"
        datetime created_at
    }
    WINNER_EDIT {
        int id PK
        int rally_id FK
        string before "me/opp (D61)"
        string after "me/opp (D61)"
        datetime created_at
    }
```

**카드를 다시 계산할 때 (D73, 세부는 제안)**
- 예전 카드, 블록, "동의하지 않아요" 기록을 지우지 않고 `revision`이 1 큰 카드를 새로 만든다. `load_blocked_keys`는 이번 경기의 모든 카드에서 기록을 찾는다
- "동의하지 않아요"만 눌렀을 때는 카드를 다시 만들지 않는다. 그 패턴은 다음 세트 카드부터 빠진다 (확정, D73)

**연결 끊김 (확정 D69, 칸 이름은 제안)**
- 끊긴 시간과 겹친 랠리는 `cut_by_gap`을 참으로 두고 분석에서 뺀다. 끊긴 동안 통째로 놓친 랠리는 행이 생기지 않고 `excluded_rallies`에도 들어가지 않는다
- 끊기기 바로 전 랠리의 승자는 끊긴 뒤의 서버로 정하지 않는다. `winner_side`를 비우고 `winner_uncertain`을 참으로 둔다. 자세한 규칙은 05의 5.7절

**선수와 시간 규칙 (확정, D53)**
- 타구·랠리의 선수는 near/far로 적는다. '나'는 `CAPTURE_SEGMENT.my_side`에만 있다: `side == my_side`이면 나, 아니면 상대
- 서로 다른 구간의 랠리를 비교할 때(승자 = 다음 서버, D38)는 먼저 '나/상대'로 바꾼다. 예: 구간 1에서 나 = near, 구간 2에서 나 = far이면, 구간 2의 첫 서버가 far일 때 구간 1 마지막 랠리의 승자는 나(near)
- `my_side`를 고치면 타구는 그대로 두고 점수와 카드를 다시 계산한다. 구간이 바뀌는 곳의 랠리 승자도 다시 정한다. 사용자가 고른 승자(`user_winner`)는 나/상대로 저장했으므로 그대로 두고 `winner_side`만 다시 계산한다 (D61)
- 시간은 모두 구간 시작을 0으로 하는 ms다. 영상 프레임에 붙어 있는 시각(WebRTC는 프레임의 pts, 녹화 파일은 파일의 pts)에서 구한다
- 경기 종료를 누르지 않으면 `ended_at`이 비므로, 마지막 세트 종료 시각을 24시간 삭제의 기준으로 쓴다 (제안)

**프레임별 인식 결과 (DB 밖 파일, 형식은 확정 D54):** 한 세트에 7만 프레임 이상이라 SQLite 대신 NumPy 압축 파일(`.npz`)로 둔다. 담당: A 트랙. 아래 세부는 (제안)이며 A 트랙이 검토한다.
- 촬영 구간마다 폴더 하나를 두고, 1분마다 새 파일로 나눠 저장한다 (제안)
- `000.npz`, `001.npz` …: 프레임 번호, 시각(ms, D53), 두 선수 관절(near/far × 17점 × x·y·확신도), 두 선수의 사람 상자(near/far × 네 값, D71), 셔틀 화면 좌표, 셔틀이 보이는지 (제안)
- `meta.json`: 형식 버전, 영상 크기, 관절 순서, 코트 네 모서리와 변환값. 코트 변환값은 프레임마다 두지 않고 여기에 한 번만 적는다 (제안)
- 못 찾은 관절과 셔틀은 0이 아니라 빈 값(NaN)으로 적는다 (제안)
- 인식이 밀려 관절을 건너뛴 프레임(D68)은 관절과 사람 상자를 모두 NaN으로 적고(같은 모델이 함께 내놓음), 못 찾은 것과 구분하도록 `pose_skipped`를 참으로 적는다 (제안)
- 코트 네 모서리와 변환값은 `CAPTURE_SEGMENT`에도 있으므로 DB 값을 기준으로 하고, 코트를 고치면 `meta.json`도 함께 고친다 (제안)
- 원본 영상과 함께 경기 종료 24시간 뒤 지운다. 코트를 고쳐 타구부터 다시 분석하는 것도 그 전까지만 된다. 시험용 촬영은 팀이 따로 보관한다 (확정, D63)

**행동 표 (DB 밖 JSON 파일, 확정 D56)**
- 코드와 함께 GitHub에서 관리한다. Docker 이미지에 넣지 않고 서버 폴더에 두어 연결하며, 카드를 만들 때마다 새로 읽는다
- 항목: `pattern_key`, `plain_text`(쉬운 설명, D6), `defend_action`(대비 행동, D8), `attack_action`(공략 행동, D8), `source`(출처, A9) (제안)
- 보여 준 문구는 `CARD_BLOCK`에 그대로 저장한다. 표를 고쳐도 예전 카드의 문구는 바뀌지 않는다. 판단 보류 블록은 비워 둔다 (제안)
- GitHub에 올릴 때 자동 시험으로 형식, 빠진 문구, 출처를 검사한다. 서버가 새로 읽은 파일이 잘못됐으면 마지막으로 제대로 읽은 내용을 계속 쓴다 (제안)

**☐ W0에 정할 것**
- ~~프레임별 결과 파일 형식~~ → **정함: `.npz` (D54).** 위의 (제안) 세부는 A 트랙이 검토
- ~~`separate_kind`처럼 여러 값이 겹칠 수 있는 필드의 표현~~ → **정함: 이유마다 참/거짓 칸 (D55).** 칸 이름 `is_serve_receive`, `is_short`, `is_own_error`는 (제안)
- ~~행동 표를 DB에 둘지 코드 안 데이터 파일로 둘지~~ → **정함: 코드와 함께 두는 JSON 파일 (D56)**

## 4.3 클래스 설계

### 클래스 다이어그램 (초안: 트랙끼리 맞닿는 주요 클래스만)

```mermaid
classDiagram
    direction LR

    class FrameSource {
        <<interface>>
        +frames() Iterator~Frame~
        +fps() float
    }
    class ReplaySource {
        +path
    }
    class WebRTCSource {
        +track
    }
    FrameSource <|.. ReplaySource
    FrameSource <|.. WebRTCSource

    class PoseDetector {
        +detect(frame) List~PersonPose~
    }
    class ShuttleTracker {
        +track(frames) List~ShuttlePoint~
    }
    class CourtMapper {
        +fit(corners)
        +to_court(points)
        +build_track(poses, shuttles) FrameTrack
    }

    class AnalysisPipeline {
        +run_live(source, segment_id)
        +finish_set(set_id, last_winner) Card
        +recompute_set(set_id) Card
        +reanalyze_segment(segment_id)
    }
    class MatchSession {
        +match_id
        +current_set
        +status
    }

    class engine {
        <<module>>
        +find_shot_candidates(…, config)
        +split_rallies(…, config)
        +sequence_shots(…, config)
        +assign_winners(…, config)
        +classify_shots(…, config)
        +label_states(…, config)
        +find_turning_point(…, config)
        +select_pattern(…, config)
        +build_card(…, config)
    }

    class Repository {
        +save_rallies(set_id, rallies)
        +load_set(set_id) SetData
        +save_card(set_id, card, elapsed_ms, clips)
    }
    class ClipService {
        +cut(video_path, start_ms, end_ms) clip_path
    }

    AnalysisPipeline --> FrameSource
    AnalysisPipeline --> PoseDetector
    AnalysisPipeline --> ShuttleTracker
    AnalysisPipeline --> CourtMapper
    AnalysisPipeline --> engine : "단계 함수를 차례로 부름"
    AnalysisPipeline --> Repository
    AnalysisPipeline --> ClipService
    AnalysisPipeline --> MatchSession
```

### 클래스·함수별 책임 (제안)

| 영역 (폴더) | 클래스 / 함수 | 책임 | 트랙 |
|---|---|---|---|
| 영상 입력 (`server/`) | `FrameSource` | 프레임 공급 인터페이스. 녹화와 실시간을 바꿔 끼움 | C |
| | `ReplaySource`, `WebRTCSource` | 녹화 파일 / WebRTC 트랙에서 프레임 읽기 | A / C |
| 인식 (`vision/`) | `PoseDetector`, `ShuttleTracker`, `CourtMapper` | 관절, 셔틀 궤적, 영상 → 코트 좌표 | A |
| 판정 엔진 (`engine/`) | 단계마다 함수 하나 (D57, 아래 표) | 타구 후보부터 카드까지 (알고리즘은 05 문서) | A·B |
| 서버 (`server/`) | `AnalysisPipeline` | 입력·인식·엔진·저장 연결, 경기 중 쌓기와 세트 종료 처리 | B·C |
| | `MatchSession` | 경기·세트 상태 (촬영 중/분석 중/완료) | C |
| | `Repository`, `ClipService` | SQLite·파일 저장, FFmpeg 클립 | C |
| | `ActionTableFile` | 행동 표 JSON 읽기 (D56) | C |
| 웹 (`web/`) | 화면 컴포넌트, `StreamClient`(WebRTC), `EventClient`(WebSocket) | 초안은 부록 `A1-screens.md` A1.6절 (제안) | C |

### 판정 엔진 함수 (함수로 만드는 것은 확정 D57, 이름은 제안)

| 순서 | 함수 | 하는 일 | 05 문서 | 담당 (D77) |
|---|---|---|---|---|
| 1 | `find_shot_candidates` | 셔틀 궤적에서 타구 후보 찾기 | 5.3절 ② | 조동화 |
| 2 | `split_rallies` | 타구 후보를 랠리로 나누고 서버 찾기 | 5.4절 | 조동화 |
| 3 | `sequence_shots` | 랠리마다 타구 순서 맞추기 (비터비) | 5.3절 ③ | 조재문 |
| 4 | `assign_winners` | 랠리 승자와 점수 정하기 | 5.4절 | 조재문 |
| 5 | `classify_shots` | 타구마다 샷 종류 정하기 (D59) | 5.5절 | 조동화 |
| 6 | `label_states` | 타구마다 공격·중립·수비 붙이기 | 5.5절 ⑤ | 조재문 |
| 7 | `find_turning_point` | 전환점 또는 따로 기록하는 이유 찾기 | 5.5절 ⑥ | 정성헌 |
| 8 | `select_pattern` | 나·상대 패턴 하나씩 고르기 | 5.6절 ⑦ | 조동화 |
| 9 | `build_card` | 행동 표에서 문구를 찾아 카드 만들기 | 5.6절 ⑧ | 정성헌 |

- 함수마다 파일을 하나씩 두고 담당이 아닌 사람은 직접 고치지 않는다. `Rally`의 칸을 바꿀 때는 조재문과 정성헌이 서로 PR을 확인한다 (D77, 제안)
- 각 함수는 입력을 받아 결과를 돌려주기만 하고, 안에 상태를 기억하지 않는다. 같은 입력과 `config`면 결과가 늘 같다
- 기준값(`[이름: PoC 후]`)은 설정 묶음 `config` 하나로 넘긴다
- DB와 파일은 서버(`AnalysisPipeline`·`Repository`)가 읽고 쓴다. 행동 표(D56)도 서버가 읽어 `build_card`에 넘긴다 (제안)
- 모델이나 연결, 경기 상태를 계속 들고 있어야 하는 인식, 영상 입력, 경기 상태, 저장 부분은 클래스로 둔다 (D57)

### 데이터 모양 (dataclass·Pydantic 구분은 확정 D58, 이름과 타입은 제안)

- 엔진 안과 인식 → 엔진 사이는 dataclass, 폰과 주고받는 API는 Pydantic을 쓴다. 엔진은 Pydantic을 불러오지 않는다
- 카드처럼 둘 다 쓰는 데이터는 서버가 dataclass → Pydantic으로 바꾼다. near/far를 '나/상대'로 바꾸는 일도 이때 한다 (제안)
- 엔진 함수는 받은 값을 고치지 않고, 칸을 채운 새 값을 돌려준다 (`frozen=True`, 제안)
- `| None`은 아직 모르거나 구할 수 없는 값이다

```python
from dataclasses import dataclass
from typing import Literal
import numpy as np

Side = Literal["near", "far"]                 # 폰에서 가까운 쪽 / 먼 쪽 (D53)
Player = Literal["me", "opp"]                 # 나 / 상대
BlockSide = Literal["mine", "opp"]            # 카드 블록 1 / 2
State = Literal["attack", "neutral", "defense", "uncertain"]      # D21·D24
WinnerSource = Literal["auto", "user_last", "user_edit"]          # D38

# ── 인식 → 엔진 ──
@dataclass(frozen=True)
class FrameTrack:                             # 촬영 구간의 프레임 N개 (.npz, D54)
    segment_id: int
    frame_no: np.ndarray                      # (N,)
    t_ms: np.ndarray                          # (N,) 구간 시작 = 0 (D53)
    poses: np.ndarray                         # (N, 2, 17, 3) near=0·far=1, x·y·확신도
    boxes: np.ndarray                         # (N, 2, 4) 사람 상자, 영상 좌표 (D71, 칸은 제안)
    pose_skipped: np.ndarray                  # (N,) 참/거짓. 밀려서 관절을 건너뛴 프레임 (D68, 칸은 제안)
    shuttle: np.ndarray                       # (N, 2) 영상 좌표, 못 찾으면 NaN. 코트 좌표로 바꾸지 않음 (D71)
    shuttle_visible: np.ndarray               # (N,) 참/거짓
    player_court: np.ndarray                  # (N, 2, 2) 선수 발의 코트 좌표(m). 파일에 없고 CourtMapper가 계산

@dataclass(frozen=True)
class ConnectionGap:                          # 영상이 오지 않은 시간 (D69, 이름은 제안)
    segment_id: int
    start_ms: int
    end_ms: int | None                        # 다시 이어지지 않았으면 None

# ── 타구와 랠리 ──
@dataclass(frozen=True)
class ShotCandidate:
    t_ms: int
    side: Side                                # 1차 판정. 순서 맞추기에서 바뀔 수 있음 (D71)
    p_near: float                             # 가까운 쪽이 쳤을 가능성 0~1 (D71, 칸은 제안)
    p_hit: float                              # 진짜 타구일 가능성 0~1

@dataclass(frozen=True)
class RallySpan:                              # 순서를 맞추기 전의 랠리 구간 (D48)
    segment_id: int
    start_ms: int
    end_ms: int
    server_side: Side                         # 불확실해도 더 그럴듯한 쪽
    server_confidence: float                  # [c_serve]와 비교
    server_box: Literal["right", "left"] | None   # 서버가 선 서비스 코트, 위치 검사용
    candidates: tuple[ShotCandidate, ...]
    cut_by_gap: bool = False                  # 끊긴 시간과 겹침 (D69)

@dataclass(frozen=True)
class SplitResult:
    rallies: tuple[RallySpan, ...]            # 끝난 랠리만
    next_ms: int                              # 다음에 이 시각부터 다시 본다

@dataclass(frozen=True)
class Shot:
    seq: int                                  # 랠리 안 순서, 1 = 서브
    side: Side
    t_ms: int
    court_x: float | None                     # 친 선수의 발 위치(m)
    court_y: float | None
    hit_height: float | None                  # 친 선수의 상자 높이에 견준 비율 (D71, 제안)
    shuttle_dir: Literal["up", "down"] | None # 친 뒤 화면에서의 셔틀 방향 (D71)
    shuttle_speed: float | None               # 친 뒤 화면 속도, 초당 상자 높이의 비율 (D71, 제안)
    confidence: float
    interpolated: bool                        # 비터비가 채운 타구 (D32)
    shot_type: str | None = None              # 묶음 수 ☐ (D27)
    state: State | None = None

@dataclass(frozen=True)
class TurningPoint:
    shot_seq: int                             # 전환점 = 진 쪽의 샷 (D19·D49·D65)
    lost_side: Side
    prev_opp_shot_group: str                  # 직전 상대 샷 묶음 (D27). '상대'는 진 쪽의 상대
    my_hit_zone: str                          # 타구 위치 칸 (D27). '내'는 진 쪽
    loss_type: str | None = None              # 득점타/강요된 범실. Should라 4월에는 비움

@dataclass(frozen=True)
class Rally:
    rally_no: int                             # 세트 안 번호
    segment_id: int
    start_ms: int
    end_ms: int
    server_side: Side
    server_confidence: float
    server_box: Literal["right", "left"] | None
    shots: tuple[Shot, ...]
    winner_side: Side | None = None           # 다음 서브가 나올 때까지 비어 있음 (D38)
    winner_source: WinnerSource | None = None
    user_winner: Player | None = None         # 사용자가 고른 승자, 나/상대 (D61)
    winner_uncertain: bool = False            # D48·D69
    position_check: Literal["ok", "fail", "unknown"] = "unknown"
    cut_by_gap: bool = False                  # 끊긴 시간과 겹침 (D69)
    excluded: bool = False                    # D24·D48·D66·D69
    exclude_reason: str | None = None
    is_serve_receive: bool = False            # D22·D55
    is_short: bool = False
    is_own_error: bool = False
    turning_point: TurningPoint | None = None

# ── 세트와 카드 ──
@dataclass(frozen=True)
class Segment:
    id: int
    seq: int
    my_side: Side                             # D53

@dataclass(frozen=True)
class WinnerResult:
    rallies: tuple[Rally, ...]
    my_score: int                             # 끊긴 적이 있으면 아는 랠리만 더한 값
    opp_score: int
    score_uncertain: bool                     # D69

@dataclass(frozen=True)
class Pattern:
    block_side: BlockSide
    pattern_key: str                          # 상대 샷 묶음 + 내 타구 위치 칸
    occurrences: int                          # 나온 랠리 수 (D50)
    losses: int                               # 전환점이 되어 잃은 랠리 수 (D50)
    evidence_rally_nos: tuple[int, ...]

@dataclass(frozen=True)
class ActionRule:                             # 행동 표 한 줄 (D56)
    pattern_key: str
    plain_text: str
    defend_action: str
    attack_action: str
    source: str

@dataclass(frozen=True)
class CardBlock:
    block_side: BlockSide
    on_hold: bool                             # 판단 보류 (D10). 참이면 아래는 비움
    pattern_key: str | None = None
    occurrences: int | None = None
    losses: int | None = None
    plain_text: str | None = None
    action_text: str | None = None
    action_source: str | None = None
    evidence_rally_nos: tuple[int, ...] = ()  # 근거 랠리 모두
    clip_rally_nos: tuple[int, ...] = ()      # 그중 클립을 만들 최근 랠리, 최대 3개 (D67, 칸은 제안)

@dataclass(frozen=True)
class Card:
    blocks: tuple[CardBlock, CardBlock]       # 블록 1(내 쪽), 블록 2(상대 쪽)
    excluded_rallies: int                     # D24·D69. 통째로 놓친 랠리는 못 셈
    gap_count: int = 0                        # 끊긴 횟수 (D69, 칸은 제안)
```

**기준값 묶음 `EngineConfig`** (dataclass, D57). 칸은 05 문서의 `[이름]`과 하나씩 대응하고, 값은 W3에 채운다.

| 쓰는 함수 | 칸 |
|---|---|
| `find_shot_candidates` | `N_gap`(ms, D64), `θ_turn`, `d_wrist`, `v_swing`, `p_hit` 비율 표, `p_near` 비율 표 (D72) |
| `split_rallies` | `v_still`, `T_ready`, `T_serve`, `T_end` |
| `sequence_shots` | `r_miss` (여기서 `P_miss`를 계산, D72) |
| `assign_winners` | `c_serve` |
| `label_states` | `h_high`, `h_low`, `t_spare`, `v_fast`, `c_min` |
| `find_turning_point` | `L_short` |
| `select_pattern` | 최소 반복(3, D10), 샷 묶음·위치 칸 나누는 법 (D27) |
| `build_card` | 블록마다 최대 클립 수(3, D67) |

- 비율 표 두 개와 `r_miss`는 라벨에서 세어 채운다. 그 전에는 05의 5.3절 임시값을 넣는다 (D72)
- 끊김 기준 `T_gap`(D69)은 엔진이 아니라 서버가 끊김을 찾을 때 쓰므로 서버 설정에 둔다 (제안)

### 엔진 함수의 입력·출력 (초안, 제안)

마지막 입력은 모두 `config: EngineConfig`라 표에서는 뺐다.

| 순서 | 함수 | 입력 | 출력 | 언제 |
|---|---|---|---|---|
| 1 | `find_shot_candidates` | `track: FrameTrack` | `list[ShotCandidate]` | 경기 중 |
| 2 | `split_rallies` | `candidates: list[ShotCandidate]`, `track: FrameTrack`, `gaps: list[ConnectionGap]`, `is_final: bool`(촬영 구간이 끝났는지) | `SplitResult` | 경기 중 |
| 3 | `sequence_shots` | `span: RallySpan`, `rally_no: int`, `track: FrameTrack` | `Rally` (타구까지 채움) | 랠리가 끝날 때 |
| 4 | `assign_winners` | `rallies: list[Rally]`(세트 전체), `segments: list[Segment]`, `gaps: list[ConnectionGap]`, `last_winner: Player \| None` | `WinnerResult` | 랠리가 끝날 때, 세트 종료 |
| 5 | `classify_shots` (D59) | `rally: Rally` | `Rally` (샷 종류를 채움) | 세트 종료 후 |
| 6 | `label_states` | `rally: Rally` | `Rally` (상태를 채움) | 세트 종료 후 (D70) |
| 7 | `find_turning_point` | `rally: Rally` | `Rally` (전환점, 제외 여부, 세 이유를 채움) | 세트 종료 후 |
| 8 | `select_pattern` | `rallies: list[Rally]`, `segments: list[Segment]`, `block_side: BlockSide`, `blocked_keys: set[str]`(그 블록에서 "동의하지 않아요"를 받은 키) | `Pattern \| None` (`None` = 판단 보류) | 세트 종료 후, 블록마다 1번 |
| 9 | `build_card` | `mine: Pattern \| None`, `opp: Pattern \| None`, `action_table: dict[str, ActionRule]`, `excluded_rallies: int`, `gap_count: int` | `Card` | 세트 종료 후 |

- 2번은 끝난 랠리만 돌려준다. 함수는 상태를 기억하지 않으므로(D57) 서버가 `next_ms` 뒤의 프레임을 모아 두었다가 다시 넘긴다
- 3번은 near로 시작하는 경우와 far로 시작하는 경우를 모두 계산하고, 고른 첫 타구로 `server_side`와 `server_confidence`를 다시 적는다 (D72, 다시 적는 것은 제안)
- 4번은 경기 중에는 `last_winner=None`으로 부르고, 맨 끝 랠리의 승자는 비워 둔다. 사용자가 고른 승자(`user_winner`)가 있으면 그것을 구간의 `my_side`로 near/far로 바꿔 쓰고, 불확실 표시는 지운다 (D61, 표시를 지우는 것은 제안)
- 2번은 끊긴 시각에 진행 중이던 랠리를 거기서 닫고 `cut_by_gap`을 참으로 둔다. 4번은 두 랠리 사이에 끊김이 있으면 다음 서버로 승자를 정하지 않고, 마지막 랠리 뒤에 끊김이 있으면 `last_winner`도 붙이지 않는다. 7번은 `cut_by_gap`이면 제외한다 (D69, 세부는 제안)
- 5~9번은 `FrameTrack` 없이 돈다. 그래서 수동 라벨만으로도 시험할 수 있다 (D40)
- 6번은 가까운 쪽 샷과 먼 쪽 샷에 다른 신호를 쓴다. 나인지 상대인지는 보지 않는다 (D60)
- 7번이 `TurningPoint`만이 아니라 `Rally`를 돌려주는 까닭: 전환점이 없을 때도 제외 여부와 겹치는 이유(D55)를 함께 돌려줘야 한다
- 7번은 상대 공격 없이 끝난 랠리에서 마지막 타구를 누가 쳤는지 본다. 진 쪽이 쳤으면 자책 범실, 이긴 쪽이 쳤으면 그 직전 진 쪽의 샷이 전환점이다 (D65, 규칙은 제안)
- 7번은 상태를 모르는 샷(`uncertain`)이 있으면 세 상태를 모두 넣어 전환점을 찾고, 결과가 모두 같을 때만 랠리를 쓴다. 다르면 `excluded`를 참으로 둔다 (D66, PoC 전 임시)
- 8번은 이긴 랠리도 받는다. 분모가 그 상황이 나온 모든 랠리이기 때문이다 (D50)
- 9번은 행동 표에 패턴 키가 없으면 그 블록을 판단 보류로 둔다 (D62)
- 9번은 근거 랠리 번호를 모두 담고, 그중 번호가 가장 큰(최근) 3개까지를 `clip_rally_nos`에 담는다. 서버는 이 랠리만 클립으로 자른다 (D67, 칸은 제안)
- 걸린 시간과 클립 경로는 엔진이 만들지 않고 서버가 저장할 때 붙인다

### 클래스 메서드의 입력·출력 (초안, 제안)

| 클래스 | 메서드 | 입력 | 출력 |
|---|---|---|---|
| `FrameSource` | `frames()` | — | `Iterator[Frame]` (`Frame`: 프레임 번호, `t_ms`, 영상 배열) |
| | `fps()` | — | `float` (실제로 받은 fps) |
| `PoseDetector` | `detect` | `frame: Frame` | `list[PersonPose]` (사람마다 17점 × x·y·확신도, 사람 상자 D71) |
| `ShuttleTracker` | `track` | `frames: list[Frame]` (잇단 프레임 여러 장) | `list[ShuttlePoint]` (x·y·보이는지) |
| `CourtMapper` | `fit` | `corners` (영상 좌표 4점) | 없음 (변환값을 보관) |
| | `to_court` | `points` (영상 좌표 M × 2. 바닥에 있는 점만: 발, 바닥에 닿은 셔틀, D71) | 코트 좌표 M × 2 (m) |
| | `build_track` | 프레임별 `PersonPose`·`ShuttlePoint` | `FrameTrack` (near/far 나누기, 칼만 필터 포함. 건너뛴 관절은 앞뒤 프레임으로 채움, D68·제안) |
| `AnalysisPipeline` | `run_live` | `source: FrameSource`, `segment_id: int` | 없음 (랠리가 끝날 때마다 저장) |
| | `finish_set` | `set_id: int`, `last_winner: Player` | `Card` (저장·클립까지 마침) |
| | `recompute_set` | `set_id: int` | `Card` (승패나 '나'를 고친 뒤) |
| | `reanalyze_segment` | `segment_id: int` | 없음 (코트를 고친 뒤 `.npz`로 타구부터 다시 분석. 24시간 안에만, D63) |
| `MatchSession` | `start_segment` / `pause` / `start_analysis` / `complete` | `segment_id: int` / — / — / — | 없음 (상태만 바꿈: 촬영 중 / 교대 중 / 분석 중 / 완료) |
| `Repository` | `save_track` / `load_track` | `FrameTrack` / `segment_id: int` | 없음 / `FrameTrack` |
| | `save_rallies` | `set_id: int`, `rallies: list[Rally]` | 없음 |
| | `load_set` | `set_id: int` | `SetData` (`segments`, `rallies`) |
| | `save_card` | `set_id: int`, `card: Card`, `elapsed_ms: int`, `clips: dict[int, str]`(랠리 번호 → 경로) | 카드 ID `int` |
| | `load_blocked_keys` | `match_id: int`, `block_side: BlockSide` | `set[str]` |
| `ActionTableFile` | `load` | — | `dict[str, ActionRule]` (잘못된 파일이면 마지막으로 제대로 읽은 내용, D56) |
| `ClipService` | `cut` | `video_path: str`, `start_ms: int`, `end_ms: int` | 클립 경로 `str` |

### 초안을 쓰며 찾은 점 7개 (2026-12-28 모두 정함)

| # | 문제 | 정한 것 | 결정 |
|---|---|---|---|
| 1 | 패턴에 "직전 상대 샷 묶음"(D27)이 필요한데 샷 종류를 정하는 단계가 없었다 | 샷 종류 함수를 상태 판정 앞에 더한다 | D59 |
| 2 | '나'는 관절, '상대'는 궤적으로 판정하면 내가 먼 쪽일 때 거꾸로 적용된다 | 가까운 쪽은 관절, 먼 쪽은 궤적으로 판정한다 | D60 |
| 3 | '나'를 고치면 사용자가 고른 승자가 뒤집힌다 | 사용자가 고른 승자는 나/상대로 저장한다 | D61 |
| 4 | 뽑힌 패턴이 행동 표에 없을 때가 정해지지 않았다 | 자동 시험으로 막고, 그래도 없으면 판단 보류 | D62 |
| 5 | 다시 계산할 때 쓰는 값 4개가 ERD에 없었다 | ERD에 더한다 | D61 |
| 6 | `[N_gap]`이 프레임 수였다 | ms로 바꾼다 | D64 |
| 7 | `.npz`를 언제까지 둘지 정하지 않았다 | 원본 영상과 함께 24시간 뒤 지운다. 코트를 고쳐 다시 분석하는 것도 그 전까지만 | D63 |

**☐ W0에 정할 것**
- 각 메서드와 엔진 함수의 입력·출력 타입 → **초안을 채움 (위의 표). A·B 트랙이 이름과 타입을 검토한다.** 찾은 점 7개는 정함 (D59~D64)
- ~~데이터를 dict, dataclass, Pydantic 중 무엇으로 주고받을지~~ → **정함: 엔진은 dataclass, API는 Pydantic (D58)**
- ~~엔진 단계를 클래스로 둘지 함수로 둘지~~ → **정함: 함수 (D57)**
- 웹 컴포넌트 구성 → **초안을 채움 (`A1-screens.md` A1.6절, 제안). C 트랙이 검토한다**

## 4.4 설계 결정

| # | 결정 | 이유 | 근거 |
|---|---|---|---|
| 1 | 판정 엔진(`engine/`)을 서버와 분리한 순수 모듈로 둔다 | 서버·GPU 없이 라벨로 시험, 판정 오류와 인식 오류 분리 | D40 |
| 2 | 녹화와 실시간 입력을 같은 `FrameSource` 인터페이스로 | 1~2월 녹화 영상으로 만든 것이 실시간에서 그대로 돎 | D18·D40 |
| 3 | 타구·랠리는 near/far 기준, '나'는 촬영 구간마다 매핑으로 | '나'를 고쳐도 타구 기록은 그대로, 양쪽 카드·복식 팀 단위 확장 가능 | D9·D53, project-summary 4.3 |
| 4 | 랠리 승자의 출처(자동/사용자 선택/사용자 수정)를 남긴다 | 승패 고치기와 정확도 시험에서 사용자 입력을 구분 | D10·D38 |
| 5 | 제외한 랠리도 지우지 않고 이유와 함께 남긴다 | 제외 비율·이유를 PoC에서 셈 | D24 |
| 6 | 프레임별 인식 결과는 DB 밖 `.npz` 파일로 | 양이 많고, 세트가 끝난 뒤 빨리 읽어야 함 | D54 |
| 7 | 행동 표는 경기와 무관한 기준 데이터이므로 DB가 아니라 JSON 파일로 둔다 | 출처·검토·수정 기록을 GitHub에서 함께 관리하고, 어디서나 같은 문구를 씀 | D56, A9 |
| 8 | 판정 엔진 단계는 클래스가 아니라 함수로 만든다 | 기억할 상태가 없고, 같은 입력이면 결과가 같아 자동 시험이 쉬움 | D57 |
| 9 | 엔진 안의 데이터는 dataclass, 폰과 주고받는 API는 Pydantic | 엔진 데이터는 우리 코드가 만들어 매번 검사할 필요가 없고, 폰에서 온 값은 받을 때 검사해야 함 | D58 |
