"""AI 单题结构化评分：强制输出分数/等级/优点/缺漏/改进建议 + 能力子维度。"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import DIFFICULTY_LABELS, SCENE_SCORE
from app.services.ai.chat import ChatService
from app.services.ai.scenarios.models import ScoreResult


async def score_question(
    db: AsyncSession,
    *,
    question: str,
    answer: str,
    follow_up: str,
    follow_up_response: str,
    difficulty: int,
    user_id: int | None,
    session_id: int | None,
) -> ScoreResult:
    svc = ChatService(db)
    result = await svc.chat(
        scene=SCENE_SCORE,
        template_vars={
            "question": question,
            "answer": answer,
            "follow_up": follow_up,
            "follow_up_response": follow_up_response,
            "difficulty": DIFFICULTY_LABELS.get(difficulty, "中级"),
        },
        result_model=ScoreResult,
        user_id=user_id,
        session_id=session_id,
    )
    return result  # type: ignore[return-value]
