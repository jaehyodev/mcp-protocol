"""
JSON-RPC 2.0 Pydantic Models
MCP 프로토콜에서 사용하는 표준 JSON-RPC 2.0 타입 정의
"""

from typing import Any, Optional, Union
from pydantic import BaseModel, Field


class JsonRpcRequest(BaseModel):
    """
    JSON-RPC 2.0 요청 메시지
    """

    jsonrpc: str = Field(default="2.0", description="JSON-RPC 버전 (항상 2.0)")
    id: Union[str, int] = Field(..., description="요청 식별자 (UUID 또는 숫자)")
    method: str = Field(..., description="호출할 메서드 이름")
    params: Optional[dict[str, Any]] = Field(
        default=None, description="메서드 파라미터"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "jsonrpc": "2.0",
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {"sse": True},
                },
            }
        }


class JsonRpcError(BaseModel):
    """
    JSON-RPC 2.0 에러 객체
    """

    code: int = Field(..., description="에러 코드")
    message: str = Field(..., description="에러 메시지")
    data: Optional[Any] = Field(default=None, description="추가 에러 정보")


class JsonRpcResponse(BaseModel):
    """
    JSON-RPC 2.0 응답 메시지
    """

    jsonrpc: str = Field(default="2.0", description="JSON-RPC 버전 (항상 2.0)")
    id: Union[str, int] = Field(..., description="요청과 매칭되는 ID")
    result: Optional[dict[str, Any]] = Field(
        default=None, description="성공 시 결과"
    )
    error: Optional[JsonRpcError] = Field(default=None, description="실패 시 에러")

    class Config:
        json_schema_extra = {
            "example": {
                "jsonrpc": "2.0",
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "result": {"protocolVersion": "2025-06-18", "serverInfo": {"name": "mcp-fastapi-server"}},
            }
        }


# 표준 JSON-RPC 에러 코드
class ErrorCode:
    PARSE_ERROR = -32700  # JSON 파싱 실패
    INVALID_REQUEST = -32600  # 요청 형식 오류
    METHOD_NOT_FOUND = -32601  # 메서드 없음
    INVALID_PARAMS = -32602  # 파라미터 오류
    INTERNAL_ERROR = -32603  # 서버 내부 오류
