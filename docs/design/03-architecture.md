# 3. 아키텍처 설계

> 상태: **초안 (2026-12-24)**. 제출 제안서 9·10·11쪽(D35~D37)과 `environments.md`(D40~D44)에서 옮겼다. 범위는 4월 데모 구성(D36).
> 표기: **확정(D번호)** / **(제안)** / ☐ = 팀이 정할 것.

## 3.1 전체 구성

### 컨텍스트 (제안서 10쪽)
```mermaid
flowchart LR
    U["👤 선수 · 학부모"] -- "찍고 · 카드 본다" --> SYS["배드민턴 세트 피드백 서비스"]
    O["상대 선수<br/>(영상에만 찍힘)"] -.-> SYS
```

### 컨테이너 (제안서 11쪽, 확정 D35~D37)
```mermaid
flowchart LR
    subgraph PHONE["폰 브라우저"]
        WEB["모바일 웹<br/>[React]<br/>촬영 · 코트 지정<br/>세트 종료 · 카드 표시"]
    end
    subgraph CLOUD["클라우드 GPU 서버 [AWS 서울, Docker]"]
        API["분석 서버<br/>[FastAPI · GPU]<br/>영상 수신 → 인식 → 판정(경기 중 쌓기)<br/>→ 세트 종료 후 카드"]
        DB[("분석 기록<br/>[SQLite]<br/>타구 · 랠리 · 카드")]
        FS[("근거 장면 클립<br/>[파일 저장소]")]
        ACT[("행동 표<br/>[JSON 파일, D56]")]
    end
    WEB -- "영상 실시간 [WebRTC]" --> API
    API -- "상태 · 세트 카드 [WebSocket]" --> WEB
    WEB -- "API · 근거 장면 재생 [HTTPS]" --> API
    API -- "읽기 · 쓰기" --> DB
    API -- "클립 저장 [FFmpeg]" --> FS
    API -- "카드 만들 때마다 읽기" --> ACT
```

### 분석 서버 내부 구성요소 (제안)
```mermaid
flowchart TB
    subgraph SERVER["분석 서버 (server/)"]
        APIL["API 계층<br/>HTTPS · WebSocket"]
        SES["세션 관리<br/>경기 · 세트 상태"]
        SRC["영상 입력<br/>WebRTC 수신 / 리플레이<br/>(같은 인터페이스, D40)"]
        REC["영상 녹화<br/>(클립용 원본)"]
        VIS["인식 (vision/)<br/>사람 · 셔틀 · 코트 좌표"]
        ENG["판정 엔진 (engine/)<br/>타구 → 랠리 → 샷 종류 → 상태 → 전환점 → 패턴 → 카드"]
        CLIP["클립 서비스<br/>FFmpeg"]
        REPO["저장소<br/>SQLite · 파일"]
        ACTF["행동 표<br/>JSON 파일 (D56)"]
    end
    APIL <--> SES
    SRC --> VIS --> ENG
    SRC --> REC --> CLIP
    ENG <--> REPO
    ACTF --> ENG
    SES --> ENG
    ENG --> CLIP
    CLIP --> REPO
    SES --> APIL
```

## 3.2 데이터 흐름

### 경기 중 (세트 촬영)
```mermaid
sequenceDiagram
    participant W as 모바일 웹
    participant S as 분석 서버
    participant V as 인식
    participant E as 판정 엔진
    participant R as 저장소
    W->>S: 영상 프레임 [WebRTC]
    S->>V: 프레임 공급 (원본은 녹화)
    V->>E: 프레임별 관절 · 셔틀 · 코트 좌표
    E->>E: 타구 후보 → 랠리가 끝나면 타구 순서 · 승패 확정
    E->>R: 타구 · 랠리 저장 (경기 중 쌓기)
    S-->>W: 상태 (연결 · fps) [WebSocket]
```

### 세트 종료 후 (30초 안에 카드, D25)
```mermaid
sequenceDiagram
    participant W as 모바일 웹
    participant S as 분석 서버
    participant E as 판정 엔진
    participant C as 클립 서비스
    participant R as 저장소
    W->>S: 세트 종료 + 마지막 랠리 승자 [HTTPS]
    S->>E: 밀린 프레임 처리 마무리
    E->>R: 세트의 타구 · 랠리 읽기
    E->>E: 샷 종류 → 상태 → 전환점 → 패턴 → 판단 보류 → 카드
    E->>C: 근거 랠리 구간
    C->>R: 클립 저장
    E->>R: 카드 저장
    S-->>W: 세트 카드 [WebSocket]
    W->>S: 근거 장면 재생 [HTTPS]
```

☐ 상세(30초 배분, 밀림 처리, 끊김 처리)는 `05-detailed-algorithms.md` 5.7절

## 3.3 아키텍처 스타일 선정 (제안)

| 수준 | 스타일 | 이유 |
|---|---|---|
| 전체 | **클라이언트-서버** (얇은 클라이언트) | 인식에 GPU가 필요해 폰 브라우저에서 돌리기 어렵다. 폰은 촬영·표시만 하고 분석은 서버가 한다. 앱 설치 없는 웹(D14)과 맞다 |
| 분석 서버 내부 | **파이프라인 (파이프와 필터)** | 영상 → 인식 → 타구 → 랠리 → 샷 종류 → 상태 → 전환점 → 패턴 → 카드가 앞 단계 출력을 받아 다음 단계로 넘기는 구조다. 단계마다 따로 시험하고 바꿀 수 있고(예: 수동 라벨을 중간 단계에 바로 넣기), 판정 오류와 인식 오류를 나눠 볼 수 있다(poc-plan) |
| 서버 → 폰 | **이벤트 푸시** (WebSocket) | 카드가 언제 준비될지 폰이 모르므로, 폰이 계속 묻는 대신 서버가 준비되면 보낸다(D35) |
| 코드 구성 | **모듈형 단일 서버** (모놀리스) | 팀 3명, 4월 구성이 서버 하나·웹 하나로 작다(D36·D40). 서비스를 여러 개로 나누면(마이크로서비스) 배포·통신 부담만 늘어난다. 대신 `vision/`·`engine/`·`server/`를 모듈로 나눠 경계를 지킨다 |

**고려했지만 고르지 않은 것 (제안)**
- 폰에서 직접 분석(온디바이스): 브라우저에서 두 모델을 60fps로 돌리기 어렵고, 기기마다 성능 차이가 크다
- 마이크로서비스: 위 표의 이유
- 경기 후 일괄 분석만: "세트가 끝나는 즉시"라는 핵심 가치(D1)와 30초 목표(D25)를 지키려면 경기 중에 쌓아야 한다(D35)

## 3.4 기술 스택

| 영역 | 기술 | 선정 이유 | 근거 |
|---|---|---|---|
| 모바일 웹 | React | 앱 설치 없이 Android·iPhone 모두 지원 | D14 |
| 브라우저 촬영·전송 | getUserMedia, WebRTC | 브라우저 표준, 실시간 영상 전송 | D14·D35 |
| 서버 → 폰 알림 | WebSocket | 상태·카드를 바로 보냄 | D35 |
| 분석 서버 | Python, FastAPI | 인식 모델(PyTorch)과 같은 언어, WebSocket 지원 | 제안서 9쪽 |
| WebRTC 서버 | aiortc (후보) | Python에서 WebRTC 수신 | environments.md |
| 사람 인식 | YOLOv8-Pose (대안 MediaPipe) | 공개 모델, 관절 추출 | project-summary 2장 |
| 셔틀 추적 | TrackNetV3 | 셔틀 전용 모델 (방송 영상 정확도 97.5%) | 예상질문 Q6 |
| 영상 처리·좌표 | OpenCV (호모그래피), 칼만 필터 | 코트 좌표 변환, 위치 정리 | project-summary 2장 |
| 판정 엔진 | Python (직접 개발, 규칙 기반) | 설명 가능한 판정 | D21 |
| 데이터 모양 | 엔진 안은 dataclass, API는 Pydantic | 엔진은 가볍게, 폰에서 온 값은 받을 때 검사 | D58 |
| 클립 | FFmpeg | 근거 랠리 구간 자르기 | D37 |
| 저장 | SQLite, 서버 디스크 | 4월 구성에 충분, 설치 부담 없음 | D36·D37 |
| 행동 표 | JSON 파일 (저장소에서 관리, Docker 이미지 밖) | 고친 기록이 남고, 이미지를 다시 만들지 않고 문구를 고침 | D56 |
| 실행 | Docker | 개발·운용·데모 같은 환경 | D41 |
| 클라우드 | AWS EC2 서울, g4dn.xlarge(T4) | 지연, 비용 | D42 |
| HTTPS | 도메인 + Let's Encrypt / 터널 / mkcert | 카메라 사용 조건 | D43 |
| 라벨링·시험 | Label Studio, pytest, GitHub Actions | 정답 데이터, 자동 시험 | poc-plan, EP0-6 |
