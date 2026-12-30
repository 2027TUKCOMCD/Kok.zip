"""분석 서버의 시작점. 지금은 서버가 켜졌는지 알려 주는 주소만 있다."""

from fastapi import FastAPI

app = FastAPI(title="배드민턴 세트 피드백 분석 서버")


@app.get("/api/health")
def health() -> dict[str, str]:
    """서버가 요청에 답할 수 있으면 ok를 돌려준다 (EP0-3의 상태 확인)."""
    return {"status": "ok"}
