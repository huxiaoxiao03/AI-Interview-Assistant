from decimal import Decimal

from pydantic import BaseModel, Field


class AiModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    provider: str = Field(default="deepseek", max_length=64)
    base_url: str = Field(min_length=1, max_length=255)
    api_key: str = Field(min_length=1, max_length=255)
    model_name: str = Field(min_length=1, max_length=128)
    max_tokens: int = Field(default=2048, ge=1, le=32768)
    temperature: Decimal = Field(default=Decimal("0.7"))
    timeout_sec: int = Field(default=60, ge=5, le=600)
    is_default: int = 0
    status: int = 1
    remark: str | None = None


class AiModelUpdate(BaseModel):
    name: str | None = None
    provider: str | None = None
    base_url: str | None = None
    api_key: str | None = Field(default=None, description="为空表示不修改密钥")
    model_name: str | None = None
    max_tokens: int | None = None
    temperature: Decimal | None = None
    timeout_sec: int | None = None
    status: int | None = None
    remark: str | None = None


def mask_api_key(api_key: str) -> str:
    """掩码展示：**** + 尾 4 位。"""
    if not api_key:
        return ""
    return "****" + api_key[-4:]
