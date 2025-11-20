"""
SSE (Server-Sent Events) 라우터
MCP SSE 전송 방식 구현
"""

import asyncio
import json
from datetime import datetime
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from src.models import JsonRpcRequest, JsonRpcResponse, ErrorCode

router = APIRouter(prefix="/api/sse", tags=["SSE"])


# ==========================================
# POST /api/sse/messages - 클라이언트 요청 처리
# ==========================================
@router.post("/messages")
async def handle_message(request: JsonRpcRequest) -> JsonRpcResponse:
    """
    JSON-RPC 요청을 처리하고 응답 반환
    - initialize, echo 등의 메서드 처리
    """

    # Initialize 메서드
    if request.method == "initialize":
        return JsonRpcResponse(
            id=request.id,
            result={
                "protocolVersion": "2025-06-18",
                "capabilities": {
                    "logging": {},
                    "prompts": {"listChanged": True},
                    "resources": {"subscribe": True, "listChanged": True},
                    "tools": {"listChanged": True},
                },
                "serverInfo": {
                    "name": "mcp-fastapi-sse-server",
                    "version": "1.0.0",
                },
            },
        )

    # Echo 메서드
    elif request.method == "echo":
        message = request.params.get("message", "") if request.params else ""
        return JsonRpcResponse(id=request.id, result={"message": message})

    # Resources/list 메서드
    elif request.method == "resources/list":
        return JsonRpcResponse(
            id=request.id,
            result={
                "resources": [
                    {
                        "uri": "file:///example.txt",
                        "name": "Example Resource",
                        "mimeType": "text/plain",
                    }
                ]
            },
        )

    # Tools/list 메서드
    elif request.method == "tools/list":
        return JsonRpcResponse(
            id=request.id,
            result={
                "tools": [
                    {
                        "name": "get_weather",
                        "description": "Get current weather",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"location": {"type": "string"}},
                            "required": ["location"],
                        },
                    }
                ]
            },
        )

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
# GET /api/sse/stream - SSE 스트림 (알림 전송)
# ==========================================
@router.get("/stream")
async def sse_stream(req: Request):
    """
    Server-Sent Events 스트림
    5초마다 서버 알림 전송
    """

    async def event_generator():
        """SSE 이벤트 생성기"""
        try:
            while True:
                # 클라이언트 연결 끊김 확인
                if await req.is_disconnected():
                    print("[SSE] Client disconnected")
                    break

                # 5초마다 알림 전송
                notification = {
                    "jsonrpc": "2.0",
                    "method": "notification/server_heartbeat",
                    "params": {
                        "timestamp": datetime.now().isoformat(),
                        "message": "Server is alive",
                    },
                }

                # SSE 형식: data: <JSON>\n\n
                yield f"data: {json.dumps(notification)}\n\n"

                await asyncio.sleep(5)

        except Exception as e:
            print(f"[SSE] Stream error: {e}")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Nginx 버퍼링 비활성화
        },
    )
