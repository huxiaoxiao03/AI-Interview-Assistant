from decimal import Decimal

from sqlalchemy import DECIMAL, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class AiModelConfig(Base, TimestampMixin):
    """AI 模型配置（OpenAI 兼容，可配置多模型）。"""

    __tablename__ = "ai_model_config"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="配置名")
    provider: Mapped[str] = mapped_column(String(64), default="deepseek", comment="服务商")
    base_url: Mapped[str] = mapped_column(String(255), nullable=False, comment="API base_url")
    api_key: Mapped[str] = mapped_column(String(255), nullable=False, comment="API Key(列表回显掩码)")
    model_name: Mapped[str] = mapped_column(String(128), nullable=False, comment="模型名,如 deepseek-chat")
    max_tokens: Mapped[int] = mapped_column(default=2048, comment="最大输出 token")
    temperature: Mapped[Decimal] = mapped_column(DECIMAL(3, 2), default=Decimal("0.7"), comment="温度")
    timeout_sec: Mapped[int] = mapped_column(default=60, comment="超时秒数")
    is_default: Mapped[int] = mapped_column(default=0, comment="1 默认模型")
    status: Mapped[int] = mapped_column(default=1, comment="1 启用 / 0 停用")
    remark: Mapped[str | None] = mapped_column(Text, comment="备注")
