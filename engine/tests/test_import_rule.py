"""엔진은 서버, 인식, DB, GPU 라이브러리를 불러오지 않는다 (D40, D58)."""

import ast
from pathlib import Path

import engine

FORBIDDEN = {
    "server", "vision", "tools",
    "fastapi", "starlette", "pydantic", "uvicorn", "aiortc",
    "sqlite3", "sqlalchemy",
    "torch", "torchvision", "ultralytics", "cv2",
}  # fmt: skip


def imported_modules(source: str) -> set[str]:
    """코드가 불러오는 모듈의 맨 앞 이름을 모은다."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def test_engine_does_not_import_forbidden_modules():
    files = sorted(Path(engine.__file__).parent.rglob("*.py"))
    assert files

    broken = {}
    for path in files:
        found = imported_modules(path.read_text(encoding="utf-8")) & FORBIDDEN
        if found:
            broken[path.name] = sorted(found)
    assert broken == {}
