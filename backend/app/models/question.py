from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin

SOURCE_MANUAL = 0  # 人工录入
SOURCE_AI = 1  # AI 生成


class Question(Base, TimestampMixin):
    """面试题库题目。"""

    __tablename__ = "question"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    job_id: Mapped[int] = mapped_column(ForeignKey("job.id"), nullable=False, index=True, comment="岗位")
    direction_id: Mapped[int | None] = mapped_column(
        ForeignKey("tech_direction.id"), nullable=True, index=True, comment="技术方向(可空=通用题)"
    )
    difficulty: Mapped[int] = mapped_column(default=1, index=True, comment="难度 1基础/2中级/3高级")
    type: Mapped[str] = mapped_column(String(32), default="THEORY", comment="题型 THEORY/SCENE/CODE/QUIZ")
    title: Mapped[str] = mapped_column(Text, nullable=False, comment="题干")
    answer: Mapped[str | None] = mapped_column(Text, comment="参考答案")
    analysis: Mapped[str | None] = mapped_column(Text, comment="解析/考点")
    keywords: Mapped[str | None] = mapped_column(String(255), comment="关键词,逗号分隔")
    source: Mapped[int] = mapped_column(default=SOURCE_MANUAL, index=True, comment="0 人工 / 1 AI 生成")
    created_by: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id"), comment="创建人")
    status: Mapped[int] = mapped_column(default=1, index=True, comment="0 下架 / 1 上架")
    hit_count: Mapped[int] = mapped_column(default=0, comment="累计被抽中次数")
