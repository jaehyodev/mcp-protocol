"""
FastAPI MCP Server
Model Context Protocol 서버 구현 (SSE + Streamable HTTP)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.routers import sse, http

# FastAPI 앱 생성
app = FastAPI(
    title="MCP FastAPI Server",
    description="Model Context Protocol implementation with SSE and Streamable HTTP",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 환경: 모든 출처 허용
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, OPTIONS 등
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(sse.router)
app.include_router(http.router)


# 헬스 체크 엔드포인트
@app.get("/")
async def root():
    """루트 엔드포인트 - 서버 상태 확인"""
    return {
        "message": "MCP FastAPI Server is running",
        "version": "1.0.0",
        "transports": ["SSE", "Streamable HTTP"],
        "endpoints": {
            "sse": {
                "messages": "POST /api/sse/messages",
                "stream": "GET /api/sse/stream",
            },
            "http": {
                "messages": "POST /api/http",
                "notifications": "GET /api/http",
            },
        },
    }


@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
