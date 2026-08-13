"""整场训练总结报告：聚合各题表现 + 雷达，生成综合报告，并可使用工具保存学习计划。"""

import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import DIFFICULTY_LABELS, SCENE_REPORT
from app.services.ai.chat import ChatService
from app.services.ai.scenarios.models import ReportResult
from app.services.ai.tools import tool_registry


async def generate_report(
    db: AsyncSession,
    *,
    job: str,
    direction: str,
    difficulty: int,
    questions_summary: list[dict],
    radar: dict[str, int],
    user_id: int | None,
    session_id: int | None,
) -> ReportResult:
    svc = ChatService(db)
    result = await svc.chat(
        scene=SCENE_REPORT,
        tools=tool_registry.tools(),
        template_vars={
            "job": job,
            "direction": direction,
            "difficulty": DIFFICULTY_LABELS.get(difficulty, "中级"),
            "questions": json.dumps(questions_summary, ensure_ascii=False),
            "radar": json.dumps(radar, ensure_ascii=False),
        },
        result_model=ReportResult,
        user_id=user_id,
        session_id=session_id,
    )
    return result  # type: ignore[return-value]
