from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class PromptTemplate(Base, TimestampMixin):
    """Prompt 模板：每个场景一条启用模板。"""

    __tablename__ = "prompt_template"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    scene: Mapped[str] = mapped_column(String(32), nullable=False, index=True, comment="场景")
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="模板名")
    model_config_id: Mapped[int | None] = mapped_column(
        ForeignKey("ai_model_config.id"), nullable=True, comment="指定模型,空=默认模型"
    )
    system_prompt: Mapped[str] = mapped_column(Text, default="", comment="系统提示(面试官人设)")
    user_template: Mapped[str] = mapped_column(Text, default="", comment="用户模板,含 {占位符}")
    params: Mapped[str | None] = mapped_column(String(255), comment="占位符名列表,逗号分隔")
    version: Mapped[int] = mapped_column(default=1, comment="版本")
    is_active: Mapped[int] = mapped_column(default=1, index=True, comment="1 启用(同 scene 唯一)")
