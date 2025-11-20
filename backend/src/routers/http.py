"""
Streamable HTTP 라우터
MCP Streamable HTTP 전송 방식 구현
"""

import asyncio
import json
from datetime import datetime
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse, JSONResponse
from src.models import JsonRpcRequest, JsonRpcResponse, ErrorCode

router = APIRouter(prefix="/api/http", tags=["Streamable HTTP"])


# ==========================================
# POST /api/http - 요청 처리 (단일 또는 스트리밍)
# ==========================================
@router.post("")
async def handle_request(request: JsonRpcRequest, req: Request):
    """
    JSON-RPC 요청 처리
    - Accept: application/json → 단일 응답
    - Accept: text/event-stream → 스트리밍 응답
    """

    accept_header = req.headers.get("accept", "application/json")

    # Stream 메서드 → SSE 스트리밍 응답
    if request.method == "stream":
        async def stream_generator():
            """5개 청크를 1초 간격으로 전송"""
            for i in range(5):
                chunk = {
                    "jsonrpc": "2.0",
                    "id": request.id,
                    "result": f"Chunk {i + 1}",
                }
                # SSE 형식
                yield f"data: {json.dumps(chunk)}\n\n"
                await asyncio.sleep(1)

            # 마지막 청크
            final_chunk = {
                "jsonrpc": "2.0",
                "id": request.id,
                "result": "Stream ended",
            }
            yield f"data: {json.dumps(final_chunk)}\n\n"

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    # 단일 응답 메서드들
    response = await handle_single_request(request)
    return JSONResponse(content=response.model_dump())


async def handle_single_request(request: JsonRpcRequest) -> JsonRpcResponse:
    """단일 JSON-RPC 응답 처리"""

    # Initialize 메서드
    if request.method == "initialize":
        return JsonRpcResponse(
            id=request.id,
            result={
                "protocolVersion": "2025-06-18",
                "capabilities": {
                    "streamableHttp": True,
                    "logging": {},
                },
                "serverInfo": {
                    "name": "mcp-fastapi-http-server",
                    "version": "1.0.0",
                },
            },
        )

    # Echo 메서드
    elif request.method == "echo":
        message = request.params.get("message", "") if request.params else ""
        return JsonRpcResponse(id=request.id, result={"message": message})

    # 메서드를 찾을 수 없음
    else:
        return JsonRpcResponse(
            id=request.id,
            error={
                "code": ErrorCode.METHOD_NOT_FOUND,
                "message": f"Method not found: {request.method}",
            },
        )


# ==========================================
# GET /api/http - SSE 알림 (선택적 장기 연결)
# ==========================================
@router.get("")
async def get_sse_notifications(req: Request):
    """
    GET SSE 연결 - 5초마다 알림 전송
    Streamable HTTP의 선택적 기능
    """

    async def event_generator():
        """SSE 이벤트 생성기"""
        try:
            while True:
                # 클라이언트 연결 끊김 확인
                if await req.is_disconnected():
                    print("[HTTP SSE] Client disconnected")
                    break

                # 5초마다 알림 전송
                notification = {
                    "jsonrpc": "2.0",
                    "method": "notification/http_heartbeat",
                    "params": {
                        "timestamp": datetime.now().isoformat(),
                        "message": "HTTP server is alive",
                    },
                }

                # SSE 형식
                yield f"data: {json.dumps(notification)}\n\n"

                await asyncio.sleep(5)

        except Exception as e:
            print(f"[HTTP SSE] Stream error: {e}")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
