"""AI 动态追问：基于原题 + 用户首答生成一条追问及参考答案。"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import DIFFICULTY_LABELS, SCENE_FOLLOW_UP
from app.services.ai.chat import ChatService
from app.services.ai.scenarios.models import FollowUpResult


async def follow_up(
    db: AsyncSession,
    *,
    question: str,
    answer: str,
    difficulty: int,
    user_id: int | None,
    session_id: int | None,
) -> FollowUpResult:
    svc = ChatService(db)
    result = await svc.chat(
        scene=SCENE_FOLLOW_UP,
        template_vars={
            "question": question,
            "answer": answer,
            "difficulty": DIFFICULTY_LABELS.get(difficulty, "中级"),
        },
        result_model=FollowUpResult,
        user_id=user_id,
        session_id=session_id,
    )
    return result  # type: ignore[return-value]
