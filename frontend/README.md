# MCP Protocol Frontend

Next.js 기반 MCP 클라이언트 UI

## 🚀 빠른 시작

```bash
# Yarn으로 의존성 설치
yarn install

# 개발 서버 실행
yarn dev
```

브라우저에서 http://localhost:3000 접속

## ⚙️ 백엔드 연결 설정

프론트엔드는 다음 FastAPI 엔드포인트와 통신합니다:

- **SSE**: `http://localhost:8000/api/sse/*`
- **HTTP**: `http://localhost:8000/api/http`
- **Stdio**: Next.js API Route `/api/stdio`

백엔드 서버가 `http://localhost:8000`에서 실행 중이어야 합니다.

## 🎨 UI 구성

### 탭

1. **Stdio** - 표준 입출력 기반 통신
2. **SSE** - Server-Sent Events
3. **Streamable HTTP** - HTTP 스트리밍

### 버튼

- **POST Init** - 프로토콜 초기화
- **POST Echo** - 메시지 에코
- **POST Stream** - 스트리밍 요청 (HTTP만)
- **GET SSE 연결** - SSE 알림 구독

### 콘솔

실시간 요청/응답 로그 표시:
- 🔵 요청 (request)
- 🟢 응답 (response)
- 🟡 알림 (notification)
- 🔴 에러 (error)

## 📦 주요 파일

```
frontend/src/
├── app/
│   ├── mcpClientSSE.ts                # SSE 클라이언트
│   ├── mcpClientStreamableHttp.ts     # HTTP 클라이언트
│   └── api/stdio/route.ts             # Stdio API Route
├── components/
│   ├── McpTest.tsx                    # 메인 컴포넌트
│   └── mcp/
│       ├── TransportTabs.tsx          # 탭 UI
│       ├── ConsoleLog.tsx             # 로그 표시
│       └── transport/                 # 제어 버튼들
└── hooks/
    ├── useTransportLogs.ts            # 로그 관리
    └── transport/                     # 클라이언트 훅들
```

## 🔧 개발 명령어

```bash
# 개발 서버
yarn dev

# 프로덕션 빌드
yarn build

# 프로덕션 서버
yarn start

# 타입 체크
yarn tsc --noEmit
```

## 📦 Yarn Offline Mirror

이 프로젝트는 Yarn Offline Mirror를 사용하여 오프라인 환경에서도 패키지 설치가 가능합니다.

- `.yarnrc` - Offline mirror 설정
- `npm_packages/` - 캐시된 패키지 저장소

## 🌐 기술 스택

- **Next.js** 16.0.3
- **React** 19.2.0
- **TypeScript** 5
- **TailwindCSS** 4
- **UUID** 13
