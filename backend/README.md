# MCP FastAPI Backend

FastAPI 기반 Model Context Protocol 서버 구현

## 🚀 빠른 시작

```bash
# uv로 의존성 설치
uv sync

# 개발 서버 실행
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 엔드포인트

### SSE (Server-Sent Events)

- `POST /api/sse/messages` - JSON-RPC 요청 처리
- `GET /api/sse/stream` - SSE 알림 스트림

### Streamable HTTP

- `POST /api/http` - JSON-RPC 요청 처리 (단일/스트리밍)
- `GET /api/http` - SSE 알림 (선택적)

### 기타

- `GET /` - 서버 정보
- `GET /health` - 헬스 체크
- `GET /docs` - Swagger UI
- `GET /redoc` - ReDoc

## 📝 JSON-RPC 메서드

### 공통

- `initialize` - 프로토콜 초기화
- `echo` - 메시지 에코

### SSE 전용

- `resources/list` - 리소스 목록
- `tools/list` - 도구 목록

### HTTP 전용

- `stream` - 스트리밍 응답 (5개 청크)

## 🔧 개발

```bash
# 린트
uv run ruff check src/

# 포맷
uv run ruff format src/

# 테스트 (추후)
uv run pytest
```

## 📦 의존성

- FastAPI 0.115+
- Uvicorn 0.32+
- Pydantic 2.10+

## 🏗️ 프로젝트 구조

```
backend/
├── src/
│   ├── main.py              # FastAPI 앱 진입점
│   ├── models/
│   │   └── jsonrpc.py      # Pydantic 모델
│   ├── routers/
│   │   ├── sse.py          # SSE 라우터
│   │   └── http.py         # HTTP 라우터
│   └── stdio_server.py     # Stdio 독립 서버
├── pyproject.toml          # uv 프로젝트 설정
└── .python-version         # Python 3.11
```
