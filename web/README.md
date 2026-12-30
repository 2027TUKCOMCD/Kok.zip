# web: 모바일 웹

폰 브라우저에서 촬영하고 카드를 보는 화면입니다. React와 TypeScript, Vite를 씁니다. 지금은 제목만 나오는 빈 화면입니다.

| 위치 | 넣을 것 |
|---|---|
| `src/pages/` | `StartPage`, `MatchPage` |
| `src/screens/` | `CourtScreen`, `RecordScreen`, `CardScreen` 같은 세부 화면 |
| `src/components/` | 여러 화면이 함께 쓰는 것 (`CameraView`, `CardBlock` 등) |
| `src/clients/` | `StreamClient`, `EventClient`, `ApiClient` |

이름은 [화면 설계](../docs/design/A1-screens.md) A1.6절의 제안입니다. 카메라와 연결은 세부 화면이 아니라 `MatchPage`가 갖습니다 (D52).

`web` 폴더에서 실행합니다.

```powershell
npm ci
npm run dev
```

| 명령 | 하는 일 |
|---|---|
| `npm run dev` | 개발용으로 화면 띄우기 |
| `npm run lint` | 코드 검사 |
| `npm run build` | 타입 검사와 배포용 파일 만들기 |
