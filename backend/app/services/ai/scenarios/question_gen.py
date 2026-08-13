"""AI 辅助出题：按岗位/方向/难度生成题目草稿（返回待管理端确认）。"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import DIFFICULTY_LABELS, SCENE_QUESTION_GEN
from app.services.ai.chat import ChatService
from app.services.ai.scenarios.models import QuestionGenResult
from app.services.ai.tools import tool_registry


async def generate(
    db: AsyncSession,
    *,
    job_name: str,
    direction_name: str,
    difficulty: int,
    count: int,
    topics: str | None,
    user_id: int | None,
) -> dict:
    svc = ChatService(db)
    result = await svc.chat(
        scene=SCENE_QUESTION_GEN,
        tools=tool_registry.tools(),
        template_vars={
            "job": job_name,
            "direction": direction_name,
            "difficulty": DIFFICULTY_LABELS.get(difficulty, "中级"),
            "count": str(count),
            "topics": topics or "由你自主选择高频考点",
        },
        result_model=QuestionGenResult,
        user_id=user_id,
    )
    return {"questions": [q.model_dump() for q in result.questions]}  # type: ignore[union-attr]
