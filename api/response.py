"""统一响应结构：{code, message, data}

约定：
- 业务成功：code=2000，HTTP 200
- 业务失败：code=4004 / 4009 / 4222，HTTP 200，由前端读 code
- 服务器错误：HTTP 500，code=5000
"""
from typing import Any

from fastapi.responses import JSONResponse


def ok(data: Any = None, message: str = "成功") -> dict:
    return {"code": 2000, "message": message, "data": data}


def fail(code: int, message: str) -> JSONResponse:
    # 用 JSONResponse 返回，避免被路由上的 response_model 校验
    return JSONResponse(
        status_code=200,
        content={"code": code, "message": message, "data": None},
    )


def server_error(message: str = "服务器内部错误") -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"code": 5000, "message": message, "data": None},
    )
