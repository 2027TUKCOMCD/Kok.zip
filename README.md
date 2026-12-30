<a id="readme-top"></a>

<div align="center">
  <h1>콕.zip</h1>
  <p><strong>스마트폰 영상 기반 배드민턴 단식 세트 피드백 서비스</strong></p>
  <p>
    <a href="docs/design/README.md">설계 문서</a>
    &middot;
    <a href="https://github.com/2027TUKCOMCD/Kok.zip/issues">이슈</a>
    &middot;
    <a href="https://github.com/2027TUKCOMCD/Kok.zip/pulls">PR</a>
  </p>
</div>

폰 웹 브라우저로 배드민턴 단식 경기를 찍으면, 세트가 끝난 뒤 30초 안에 **내가 점수를 잃은 이유**와 **상대가 점수를 잃은 이유**, 그리고 **다음 세트에 할 행동**을 카드로 보여 주는 서비스입니다.

<details>
  <summary>목차</summary>
  <ol>
    <li><a href="#프로젝트-소개">프로젝트 소개</a>
      <ul>
        <li><a href="#개발-배경">개발 배경</a></li>
        <li><a href="#4월-데모까지-만들-기능">4월 데모까지 만들 기능</a></li>
        <li><a href="#전체-흐름">전체 흐름</a></li>
        <li><a href="#사용-기술">사용 기술</a></li>
      </ul>
    </li>
    <li><a href="#폴더-구조">폴더 구조</a></li>
    <li><a href="#시작하기">시작하기</a>
      <ul>
        <li><a href="#필요한-프로그램">필요한 프로그램</a></li>
        <li><a href="#설치">설치</a></li>
      </ul>
    </li>
    <li><a href="#실행과-시험">실행과 시험</a></li>
    <li><a href="#로드맵">로드맵</a></li>
    <li><a href="#함께-개발하는-방법">함께 개발하는 방법</a>
      <ul>
        <li><a href="#브랜치와-pr">브랜치와 PR</a></li>
        <li><a href="#저장소에-올리지-않는-것">저장소에 올리지 않는 것</a></li>
      </ul>
    </li>
    <li><a href="#설계-문서">설계 문서</a></li>
    <li><a href="#라이선스">라이선스</a></li>
    <li><a href="#팀원">팀원</a></li>
    <li><a href="#참고한-자료">참고한 자료</a></li>
  </ol>
</details>

## 프로젝트 소개

한국공학대학교 컴퓨터공학부 종합설계(캡스톤디자인) 졸업작품입니다.

### 개발 배경

코치 없이 경기하는 동호인은 세트를 지고도 "그냥 밀렸다"는 느낌만 남는 경우가 많습니다. 점수를 잃은 원인은 마지막 샷보다 그 전에 주도권이 상대에게 넘어간 순간(전환점)에 있는 경우가 많지만, 경기 중에는 확인하기 어렵습니다.

이 서비스는 그 전환점을 찾아, 경기가 다 끝난 뒤가 아니라 **다음 세트를 시작하기 전에** 알려 주는 것을 목표로 합니다.

### 4월 데모까지 만들 기능

- 앱을 설치하지 않고 폰 웹 브라우저로 촬영
- 촬영 중 영상을 분석 서버로 보내 타구와 랠리를 자동으로 기록
- 랠리마다 누가 이겼는지, 어느 샷에서 주도권이 넘어갔는지 판정
- 세트가 끝나면 나와 상대의 실점 패턴을 하나씩 골라 카드로 표시
- 카드의 근거가 된 랠리 영상 재생
- 3번 이상 반복된 패턴이 없으면 억지로 말하지 않고 "판단 보류"로 표시

### 전체 흐름

```mermaid
flowchart LR
    WEB["모바일 웹<br/>촬영 · 카드 표시"] -- "경기 영상 (WebRTC)" --> SERVER["분석 서버"]
    SERVER --> VISION["인식<br/>사람 · 셔틀 · 코트"]
    VISION --> ENGINE["판정 엔진<br/>타구 → 랠리 → 전환점 → 패턴"]
    ENGINE --> CARD["세트 카드<br/>근거 영상"]
    CARD -- "카드 (WebSocket)<br/>근거 영상 (HTTPS)" --> WEB
```

경기 중에는 타구와 랠리 기록을 쌓고, 세트 종료 버튼을 누르면 전환점과 패턴을 찾아 카드를 만듭니다.

### 사용 기술

**기본 파일에 들어 있는 기술**

[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev) [![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org) [![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev) [![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org) [![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)

**앞으로 넣을 기술 (예정)**

[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org) [![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org) [![WebRTC](https://img.shields.io/badge/WebRTC-333333?style=for-the-badge&logo=webrtc&logoColor=white)](https://webrtc.org) [![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org) [![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org) [![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com)

사람 자세는 YOLOv8-Pose, 셔틀 위치는 TrackNetV3로 찾을 예정입니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 폴더 구조

| 폴더 | 내용 | 주요 기술 (예정) |
|---|---|---|
| `vision/` | 인식: 사람, 셔틀, 코트 좌표 | PyTorch, YOLOv8-Pose, TrackNetV3, OpenCV |
| `engine/` | 판정 엔진: 타구 기록을 받아 카드 내용을 만듦 | Python |
| `server/` | 분석 서버: 영상 수신, API, 카드 전송 | FastAPI, WebRTC, WebSocket, SQLite, FFmpeg |
| `web/` | 모바일 웹: 촬영, 코트 지정, 카드 화면 | React |
| `tools/` | 라벨 변환, 정확도 시험 도구 | Python, pytest |
| `docs/` | 설계 문서 | Markdown |

`engine/`은 서버나 GPU 없이도 시험할 수 있게 `server/`와 분리합니다. `server/`가 `engine/`을 불러 쓰고, 반대로는 불러 쓰지 않습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 시작하기

### 필요한 프로그램

| 프로그램 | 버전 | 쓰는 곳 |
|---|---|---|
| Python | 3.12 (팀 확인 전 제안) | `vision/`, `engine/`, `server/`, `tools/` |
| Node.js | 22.12 이상 또는 24 LTS (팀 확인 전 제안) | `web/` |
| FFmpeg | 정하면 적기 | `server/` |
| Docker | 정하면 적기 | 분석 서버 실행 |

### 설치

1. 저장소를 받습니다.

   ```bash
   git clone https://github.com/2027TUKCOMCD/Kok.zip.git
   cd Kok.zip
   ```

2. Python 가상환경을 만들고 패키지를 설치합니다. 저장소 맨 위에서 한 번만 합니다 (Windows PowerShell).

   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements-dev.txt
   ```

3. 웹 패키지를 설치합니다.

   ```powershell
   cd web
   npm ci
   ```

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 실행과 시험

| 대상 | 실행 | 시험 |
|---|---|---|
| Python 전체 (저장소 맨 위에서) | 해당 없음 | `.venv\Scripts\python -m pytest` |
| 분석 서버 (저장소 맨 위에서) | `.venv\Scripts\python -m uvicorn server.main:app --reload` | `.venv\Scripts\python -m pytest server` |
| 모바일 웹 (`web` 폴더에서) | `npm run dev` | `npm run lint`, `npm run build` |

지금 서버에는 켜졌는지 확인하는 `/api/health`만 있고, 웹은 제목만 나옵니다. 인식과 판정 코드는 아직 없습니다.

모델 가중치는 저장소에 없습니다. 내려받는 스크립트를 만들면 여기에 사용법을 적습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 로드맵

- [ ] **2026년 12월:** 설계
- [ ] **2027년 1~2월:** 녹화 영상으로 인식, 판정, 카드까지 연결
- [ ] **2027년 2~3월:** 폰 실시간 촬영 연결, 데모 준비
- [ ] **2027년 4월:** 데모 발표
- [ ] **2027년 6월:** 최종 데모

1주 단위 일정은 [주차별 계획](docs/sprint-backlog.md), 등록된 할 일은 [이슈 목록](https://github.com/2027TUKCOMCD/Kok.zip/issues)에서 볼 수 있습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 함께 개발하는 방법

### 브랜치와 PR

1. `main`에는 직접 올리지 않고, 작업마다 브랜치를 만듭니다.
2. 작업이 끝나면 PR을 만들고 팀원 1명 이상의 확인을 받은 뒤 합칩니다.
3. 자동 시험이 생긴 뒤에는 시험을 통과한 PR만 합칩니다.
4. 설계가 바뀌면 같은 PR에서 `docs/`도 고칩니다.

```bash
git switch main
git pull
git switch -c feat/web-camera
```

| 브랜치 이름과 커밋 앞말 | 언제 쓰나 | 커밋 예시 |
|---|---|---|
| `feat` | 새 기능 | `feat: 코트 네 모서리 지정 화면 추가` |
| `fix` | 오류 수정 | `fix: 랠리 끝을 두 번 세는 문제 수정` |
| `docs` | 문서 | `docs: 설치 방법 추가` |
| `test` | 시험 | `test: 타구 순서 시험 추가` |
| `chore` | 설정, 폴더 정리 등 | `chore: 폴더 구조 추가` |

### 저장소에 올리지 않는 것

- **경기 영상과 사진:** 찍힌 사람의 개인정보이고 용량이 큽니다. 팀 공유 드라이브에 둡니다.
- **모델 가중치:** 내려받기 스크립트로 받습니다.
- **비밀번호, API 키, 인증서:** 각자 `.env` 파일에 두고, 필요한 항목의 이름만 `.env.example`에 적습니다.

`.gitignore`가 영상, 가중치, `.env` 등을 막아 줍니다. 사진은 화면에 쓰는 그림과 구분할 수 없어 막지 않으니, 올리기 전에 `git status`로 확인합니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 설계 문서

| 문서 | 내용 |
|---|---|
| [설계 문서 안내](docs/design/README.md) | 문서 구성과 읽는 순서 |
| [프로젝트 계획](docs/design/01-project-plan.md) | 개발 방식, 일정, 위험 관리 |
| [요구사항](docs/design/02-requirements.md) | 유스케이스, 기능, API |
| [아키텍처](docs/design/03-architecture.md) | 전체 구성, 데이터 흐름, 기술 스택 |
| [클래스와 데이터](docs/design/04-detailed-class-data.md) | 데이터 모델, 클래스 |
| [알고리즘](docs/design/05-detailed-algorithms.md) | 판정 단계별 처리 방법 |
| [화면 설계](docs/design/A1-screens.md) | 화면 흐름과 구성 |
| [결정 기록](docs/decisions.md) | 정한 내용과 이유 |
| [할 일 목록](docs/backlog.md) | 4월 데모까지 만들 항목과 완료 조건 |
| [주차별 계획](docs/sprint-backlog.md) | 1주 단위 일정 |
| [환경](docs/environments.md) | 개발, 운용, 데모 환경 |
| [PoC 계획](docs/poc-plan.md) | 1월 기술 검증 |

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 라이선스

아직 정하지 않았습니다. 정하면 `LICENSE` 파일과 함께 여기에 적습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 팀원

| 이름 | 담당 |
|---|---|
| 조재문 (팀장) | 판정 엔진, 웹 화면 |
| 조동화 | 인식, 데이터, 판정 엔진 일부 |
| 정성헌 | 판정 엔진, 서버, 웹 화면 일부 |

프로젝트 주소: [github.com/2027TUKCOMCD/Kok.zip](https://github.com/2027TUKCOMCD/Kok.zip)

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

## 참고한 자료

- [Best-README-Template](https://github.com/othneildrew/Best-README-Template): 이 README의 구성
- [Shields.io](https://shields.io): 기술 배지

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>
