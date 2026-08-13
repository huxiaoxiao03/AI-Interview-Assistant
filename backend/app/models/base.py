from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class TimestampMixin:
    """created_at / updated_at 公共字段。"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        comment="更新时间",
    )


# 难度
DIFFICULTY_EASY = 1
DIFFICULTY_MEDIUM = 2
DIFFICULTY_HARD = 3

DIFFICULTY_LABELS = {
    DIFFICULTY_EASY: "基础",
    DIFFICULTY_MEDIUM: "中级",
    DIFFICULTY_HARD: "高级",
}

# 题目类型
TYPE_THEORY = "THEORY"
TYPE_SCENE = "SCENE"
TYPE_CODE = "CODE"
TYPE_QUIZ = "QUIZ"

# 训练会话状态
SESSION_CREATED = "CREATED"
SESSION_IN_PROGRESS = "IN_PROGRESS"
SESSION_FINISHED = "FINISHED"

# 会话内题目状态
SQ_PENDING = "PENDING"
SQ_ANSWERED = "ANSWERED"
SQ_FOLLOWUP_ASKED = "FOLLOWUP_ASKED"
SQ_FOLLOWUP_ANSWERED = "FOLLOWUP_ANSWERED"
SQ_SCORED = "SCORED"
SQ_FAILED = "FAILED"

# Prompt 场景
SCENE_FOLLOW_UP = "FOLLOW_UP"
SCENE_SCORE = "SCORE"
SCENE_REPORT = "REPORT"
SCENE_QUESTION_GEN = "QUESTION_GEN"
SCENE_STUDY_ADVICE = "STUDY_ADVICE"
SCENE_MODEL_TEST = "MODEL_TEST"
SCENE_AGENT = "AGENT"

ALL_SCENES = [
    SCENE_FOLLOW_UP,
    SCENE_SCORE,
    SCENE_REPORT,
    SCENE_QUESTION_GEN,
    SCENE_STUDY_ADVICE,
    SCENE_MODEL_TEST,
]
