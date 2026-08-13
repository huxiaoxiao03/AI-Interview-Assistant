"""AI 学习建议：基于能力雷达 + 薄弱项生成学习计划，并可调用工具落库。"""

import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import SCENE_STUDY_ADVICE
from app.services.ai.chat import ChatService
from app.services.ai.scenarios.models import StudyAdviceResult
from app.services.ai.tools import tool_registry


async def generate_advice(
    db: AsyncSession,
    *,
    radar: dict[str, int],
    weaknesses: list[str],
    user_id: int | None,
    session_id: int | None,
) -> StudyAdviceResult:
    svc = ChatService(db)
    result = await svc.chat(
        scene=SCENE_STUDY_ADVICE,
        tools=tool_registry.tools(),
        template_vars={
            "radar": json.dumps(radar, ensure_ascii=False),
            "weaknesses": json.dumps(weaknesses, ensure_ascii=False),
        },
        result_model=StudyAdviceResult,
        user_id=user_id,
        session_id=session_id,
    )
    return result  # type: ignore[return-value]
