# vision: 인식

영상에서 사람, 셔틀, 코트 좌표를 구합니다. 아직 인식 코드는 없습니다.

| 위치 | 넣을 것 |
|---|---|
| `src/vision/` | `PoseDetector`, `ShuttleTracker`, `CourtMapper` ([04 문서](../docs/design/04-detailed-class-data.md) 4.3절, 제안) |
| `tests/` | 인식 시험 |

- PyTorch, YOLOv8-Pose, TrackNetV3, OpenCV는 아직 설치 목록에 없습니다. 쓰기 시작할 때 `pyproject.toml`의 `dependencies`에 더합니다. PyTorch는 GPU에 따라 설치 방법이 다릅니다.
- 모델 가중치와 영상은 저장소에 넣지 않습니다 (D40).
