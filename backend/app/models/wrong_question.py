from datetime import datetime
from decimal import Decimal

from sqlalchemy import DECIMAL, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class WrongQuestion(Base, TimestampMixin):
    """错题本。"""

    __tablename__ = "wrong_question"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(
        ForeignKey("sys_user.id"), nullable=False, index=True, comment="用户"
    )
    session_question_id: Mapped[int | None] = mapped_column(
        ForeignKey("session_question.id"), nullable=True, comment="来源会话题"
    )
    question_id: Mapped[int | None] = mapped_column(ForeignKey("question.id"), nullable=True, comment="题库题")
    question_text: Mapped[str] = mapped_column(Text, nullable=False, comment="题干快照")
    my_answer: Mapped[str | None] = mapped_column(Text, comment="我的错误回答")
    score: Mapped[Decimal | None] = mapped_column(DECIMAL(5, 2), comment="当时分数")
    reason: Mapped[str | None] = mapped_column(Text, comment="错因(评分缺漏)")
    review_count: Mapped[int] = mapped_column(default=0, comment="复盘次数")
    last_review_at: Mapped[datetime | None] = mapped_column(DateTime, comment="最近复盘时间")
