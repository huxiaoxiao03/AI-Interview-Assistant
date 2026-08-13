from datetime import datetime
from decimal import Decimal

from sqlalchemy import DECIMAL, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class TrainingSession(Base, TimestampMixin):
    """训练会话（一场面试训练）。"""

    __tablename__ = "training_session"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(
        ForeignKey("sys_user.id"), nullable=False, index=True, comment="用户"
    )
    job_id: Mapped[int] = mapped_column(ForeignKey("job.id"), comment="岗位")
    direction_id: Mapped[int | None] = mapped_column(
        ForeignKey("tech_direction.id"), nullable=True, comment="技术方向"
    )
    difficulty: Mapped[int] = mapped_column(default=1, comment="目标难度")
    title: Mapped[str] = mapped_column(String(128), comment="会话标题")
    status: Mapped[str] = mapped_column(
        String(32), default="CREATED", index=True, comment="CREATED/IN_PROGRESS/FINISHED"
    )
    total_count: Mapped[int] = mapped_column(default=0, comment="计划题数")
    answered_count: Mapped[int] = mapped_column(default=0, comment="已评分题数")
    overall_score: Mapped[Decimal | None] = mapped_column(DECIMAL(5, 2), comment="整场总分")
    grade: Mapped[str | None] = mapped_column(String(16), comment="整场等级")
    report_json: Mapped[str | None] = mapped_column(Text, comment="整场报告原始 JSON")
    radar_json: Mapped[str | None] = mapped_column(Text, comment="能力雷达维度 JSON")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, comment="开始时间")
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, comment="结束时间")


class SessionQuestion(Base, TimestampMixin):
    """会话内题目（快照式：存题干/类型/难度副本，支持回放）。"""

    __tablename__ = "session_question"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    session_id: Mapped[int] = mapped_column(
        ForeignKey("training_session.id", ondelete="CASCADE"), nullable=False, index=True, comment="会话"
    )
    question_id: Mapped[int | None] = mapped_column(
        ForeignKey("question.id"), nullable=True, comment="题库题(可空=AI 生成题)"
    )
    # 快照
    question_text: Mapped[str] = mapped_column(Text, nullable=False, comment="题干快照")
    question_type: Mapped[str] = mapped_column(String(32), default="THEORY", comment="题型快照")
    difficulty: Mapped[int] = mapped_column(default=1, comment="难度快照")

    order_no: Mapped[int] = mapped_column(default=1, comment="出场顺序")
    status: Mapped[str] = mapped_column(
        String(32), default="PENDING", index=True, comment="PENDING→ANSWERED→FOLLOWUP_ASKED→FOLLOWUP_ANSWERED→SCORED/FAILED"
    )

    answer_text: Mapped[str | None] = mapped_column(Text, comment="用户作答")
    follow_up_text: Mapped[str | None] = mapped_column(Text, comment="AI 追问")
    follow_up_answer: Mapped[str | None] = mapped_column(Text, comment="追问参考答案(前端折叠)")
    follow_up_intent: Mapped[str | None] = mapped_column(String(255), comment="追问意图")
    follow_up_response: Mapped[str | None] = mapped_column(Text, comment="用户对追问的回答")

    score: Mapped[Decimal | None] = mapped_column(DECIMAL(5, 2), comment="单题分数")
    score_grade: Mapped[str | None] = mapped_column(String(16), comment="单题等级")
    strengths: Mapped[str | None] = mapped_column(Text, comment="优点(JSON 数组)")
    problems: Mapped[str | None] = mapped_column(Text, comment="缺漏(JSON 数组)")
    suggestions: Mapped[str | None] = mapped_column(Text, comment="改进建议(JSON 数组)")
    ability_json: Mapped[str | None] = mapped_column(Text, comment="雷达子维度 JSON")
    score_json: Mapped[str | None] = mapped_column(Text, comment="评分原始 JSON 全量备份")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<SessionQuestion id={self.id} status={self.status} order={self.order_no}>"
