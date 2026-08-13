from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


def ok(data: Any = None, msg: str = "ok") -> dict:
    return {"code": 0, "msg": msg, "data": data}


def fail(msg: str = "error", code: int = 1, data: Any = None) -> dict:
    return {"code": code, "msg": msg, "data": data}


class PageQuery(BaseModel):
    page: int = Field(default=1, ge=1, description="页码从 1 开始")
    size: int = Field(default=10, ge=1, le=100, description="每页条数")
    keyword: str | None = Field(default=None, description="通用关键字")


class PageResult(BaseModel, Generic[T]):
    total: int
    items: list[T]
    page: int
    size: int
