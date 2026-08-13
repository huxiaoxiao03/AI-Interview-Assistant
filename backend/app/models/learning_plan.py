from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class LearningPlan(Base, TimestampMixin):
    """学习计划（Tool Calling 中 save_learning_plan 的落库目标）。"""

    __tablename__ = "learning_plan"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(
        ForeignKey("sys_user.id"), nullable=False, index=True, comment="用户"
    )
    session_id: Mapped[int | None] = mapped_column(
        ForeignKey("training_session.id"), nullable=True, comment="来源会话"
    )
    title: Mapped[str] = mapped_column(String(128), nullable=False, comment="计划标题")
    content: Mapped[str | None] = mapped_column(Text, comment="计划内容(JSON/markdown)")
