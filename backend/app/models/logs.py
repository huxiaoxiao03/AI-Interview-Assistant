from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class AiCallLog(Base, TimestampMixin):
    """AI 调用日志。"""

    __tablename__ = "ai_call_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True, index=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("training_session.id"), nullable=True)
    model_config_id: Mapped[int | None] = mapped_column(
        ForeignKey("ai_model_config.id"), nullable=True, index=True
    )
    model_name: Mapped[str | None] = mapped_column(String(128), index=True, comment="模型名快照")
    scene: Mapped[str] = mapped_column(String(32), index=True, comment="场景")
    prompt_tokens: Mapped[int] = mapped_column(default=0, comment="输入 token")
    completion_tokens: Mapped[int] = mapped_column(default=0, comment="输出 token")
    total_tokens: Mapped[int] = mapped_column(default=0, comment="总 token")
    latency_ms: Mapped[int] = mapped_column(default=0, comment="耗时 ms")
    success: Mapped[int] = mapped_column(default=1, index=True, comment="1 成功 / 0 失败")
    error_message: Mapped[str | None] = mapped_column(Text, comment="错误信息")
    request_snapshot: Mapped[str | None] = mapped_column(Text, comment="请求消息截断(不含密钥)")
    response_snapshot: Mapped[str | None] = mapped_column(Text, comment="回复截断")
    has_tool_calls: Mapped[int] = mapped_column(default=0, comment="是否包含工具调用")


class ToolCallLog(Base, TimestampMixin):
    """工具调用日志（Function / Tool Calling）。"""

    __tablename__ = "tool_call_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), nullable=True, index=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("training_session.id"), nullable=True, index=True)
    ai_call_log_id: Mapped[int | None] = mapped_column(
        ForeignKey("ai_call_log.id"), nullable=True, comment="所属 AI 调用"
    )
    tool_name: Mapped[str] = mapped_column(String(64), index=True, comment="工具名")
    arguments: Mapped[str | None] = mapped_column(Text, comment="参数 JSON")
    result: Mapped[str | None] = mapped_column(Text, comment="结果 JSON/文本")
    success: Mapped[int] = mapped_column(default=1, comment="1 成功 / 0 失败")
    error_message: Mapped[str | None] = mapped_column(Text, comment="错误信息")
    latency_ms: Mapped[int] = mapped_column(default=0, comment="耗时 ms")
