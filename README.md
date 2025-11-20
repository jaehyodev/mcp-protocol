# MCP Protocol (FastAPI + Next.js)

Model Context Protocol 구현 - FastAPI 백엔드와 Next.js 프론트엔드

## 🎯 프로젝트 개요

MCP (Model Context Protocol)의 세 가지 전송 방식을 FastAPI로 구현한 프로젝트입니다.

- **Frontend**: Next.js 16 + React 19 + TailwindCSS 4
- **Backend**: FastAPI + Pydantic + uvicorn
- **Package Manager**:
  - Frontend: Yarn (offline mirror)
  - Backend: uv

## 📂 프로젝트 구조

```
mcp-protocol/
├── frontend/                # Next.js 프론트엔드
│   ├── src/
│   │   ├── app/
│   │   │   ├── api/stdio/route.ts      # Stdio API Route
│   │   │   ├── mcpClientSSE.ts         # SSE 클라이언트
│   │   │   └── mcpClientStreamableHttp.ts  # HTTP 클라이언트
│   │   ├── components/                 # UI 컴포넌트
│   │   ├── hooks/                      # React 훅
│   │   └── types/                      # TypeScript 타입
│   ├── package.json
│   └── .yarnrc                        # Yarn offline mirror
│
├── backend/                 # FastAPI 백엔드
│   ├── src/
│   │   ├── main.py                    # FastAPI 앱
│   │   ├── models/
│   │   │   └── jsonrpc.py            # Pydantic 모델
│   │   ├── routers/
│   │   │   ├── sse.py                # SSE 라우터
│   │   │   └── http.py               # Streamable HTTP 라우터
│   │   └── stdio_server.py           # Stdio 독립 서버
│   ├── pyproject.toml                # uv 프로젝트 설정
│   └── .python-version               # Python 버전
│
└── README.md
```

## 🚀 설치 및 실행

### 사전 요구사항

- **Node.js** 18+ (프론트엔드)
- **Python** 3.11+ (백엔드)
- **Yarn** 1.22+ (프론트엔드 패키지 관리)
- **uv** (백엔드 패키지 관리)

### 1. Backend 설정 (FastAPI)

```bash
cd backend

# uv로 의존성 설치
uv sync

# 개발 서버 실행 (포트 8000)
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**별도 Stdio 서버 실행** (선택사항):
```bash
# Stdio 서버 (포트 없음, stdin/stdout)
uv run python src/stdio_server.py stdio
```

### 2. Frontend 설정 (Next.js)

```bash
cd frontend

# Yarn으로 의존성 설치
yarn install

# 개발 서버 실행 (포트 3000)
yarn dev
```

### 3. 브라우저 접속

- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs
- Backend Health: http://localhost:8000/health

## 📡 전송 방식별 엔드포인트

### SSE (Server-Sent Events)

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| POST | `/api/sse/messages` | 클라이언트 → 서버 요청 (initialize, echo 등) |
| GET | `/api/sse/stream` | 서버 → 클라이언트 알림 스트림 (5초마다) |

**사용 예시:**
```bash
# Initialize
curl -X POST http://localhost:8000/api/sse/messages \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"1","method":"initialize","params":{}}'

# SSE 스트림 구독
curl -N http://localhost:8000/api/sse/stream
```

### Streamable HTTP

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| POST | `/api/http` | 요청 처리 (단일 또는 스트리밍) |
| GET | `/api/http` | SSE 알림 (선택적 장기 연결) |

**사용 예시:**
```bash
# 단일 응답 (Echo)
curl -X POST http://localhost:8000/api/http \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{"jsonrpc":"2.0","id":"1","method":"echo","params":{"message":"hello"}}'

# 스트리밍 응답 (Stream)
curl -X POST http://localhost:8000/api/http \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc":"2.0","id":"1","method":"stream","params":{}}'

# GET SSE 알림
curl -N http://localhost:8000/api/http
```

### Stdio

Stdio는 FastAPI가 직접 처리하지 않고, Next.js API Route(`/api/stdio`)가 프록시 역할을 합니다.

```bash
# Stdio 서버를 별도로 실행한 후
uv run python src/stdio_server.py stdio

# Next.js API Route를 통해 통신
# (브라우저 UI에서 Stdio 탭 사용)
```

## 🔧 개발 명령어

### Backend

```bash
cd backend

# 의존성 설치
uv sync

# 개발 서버 (hot reload)
uv run uvicorn src.main:app --reload

# Stdio 서버
uv run python src/stdio_server.py stdio

# 테스트 (추후)
uv run pytest

# 린트
uv run ruff check src/
```

### Frontend

```bash
cd frontend

# 의존성 설치
yarn install

# 개발 서버
yarn dev

# 프로덕션 빌드
yarn build

# 프로덕션 서버
yarn start
```

## 📝 JSON-RPC 2.0 메서드

### 공통 메서드

| 메서드 | 파라미터 | 응답 | 설명 |
|--------|---------|------|------|
| `initialize` | `{protocolVersion, capabilities, clientInfo}` | `{protocolVersion, serverInfo}` | 프로토콜 초기화 |
| `echo` | `{message: string}` | `{message: string}` | 메시지 에코 |
| `resources/list` | `{}` | `{resources: [...]}` | 리소스 목록 (SSE만) |
| `tools/list` | `{}` | `{tools: [...]}` | 도구 목록 (SSE만) |

### 스트리밍 메서드 (HTTP만)

| 메서드 | 파라미터 | 응답 | 설명 |
|--------|---------|------|------|
| `stream` | `{}` | SSE Stream | 5개 청크를 1초 간격으로 전송 |

## 🎨 UI 구성

브라우저에서 `http://localhost:3000` 접속 시:

1. **탭 전환**: Stdio / SSE / Streamable HTTP
2. **제어 버튼**:
   - Stdio: Init, Echo
   - SSE: SSE 연결, Init, Echo
   - HTTP: Init, Echo, Stream, GET SSE 연결
3. **콘솔 로그**: 실시간 요청/응답 로그 표시

## 🔄 기존 프로젝트와의 차이점

| 항목 | mcp-client (기존) | mcp-protocol (신규) |
|------|------------------|-------------------|
| Backend | Python `http.server` | FastAPI |
| 포트 | SSE(8001), HTTP(8002) | 통합 포트(8000) |
| 엔드포인트 | `/messages`, `/sse` | `/api/sse/messages`, `/api/sse/stream` |
| 타입 검증 | 수동 | Pydantic 자동 검증 |
| 문서화 | 없음 | Swagger UI (`/docs`) |
| 비동기 | 스레드 기반 | asyncio 기반 |

## 🧪 테스트

### 수동 테스트

1. Backend 실행: `uv run uvicorn src.main:app --reload`
2. Frontend 실행: `yarn dev`
3. 브라우저에서 각 탭 테스트:
   - SSE: 연결 → Init → Echo 순서로 테스트
   - HTTP: Init → Echo → Stream → GET SSE 연결

### API 테스트 (curl)

```bash
# SSE Initialize
curl -X POST http://localhost:8000/api/sse/messages \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"test-1","method":"initialize","params":{"protocolVersion":"2025-06-18"}}'

# HTTP Stream
curl -N -X POST http://localhost:8000/api/http \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc":"2.0","id":"stream-1","method":"stream"}'
```

## 📚 참고 문서

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [uv 공식 문서](https://docs.astral.sh/uv/)
- [JSON-RPC 2.0 스펙](https://www.jsonrpc.org/specification)
- [Server-Sent Events - MDN](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

## 📄 라이선스

MIT
