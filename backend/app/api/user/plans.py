import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_current_user, get_db, paginate
from app.models.base import SQ_SCORED
from app.models.learning_plan import LearningPlan
from app.models.training import SessionQuestion, TrainingSession
from app.models.user import User
from app.schemas.common import ok
from app.services.training_service import aggregate_radar

router = APIRouter(prefix="", tags=["学习建议"])


@router.post("/study/advice")
async def generate_study_advice(
    session_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """AI 生成学习建议（基于雷达 + 薄弱项），并通过工具落库学习计划。"""
    from app.services.ai.scenarios.study import generate_advice

    radar: dict = {k: 0 for k in ["knowledge", "depth", "expression", "logic", "expansion"]}
    weaknesses: list[str] = []

    if session_id:
        session = await db.get(TrainingSession, session_id)
        if not session or session.user_id != user.id:
            raise HTTPException(status_code=404, detail="训练会话不存在")
        rows = await db.scalars(
            select(SessionQuestion)
            .where(SessionQuestion.session_id == session_id, SessionQuestion.status == SQ_SCORED)
        )
        scored = list(rows)
        radar = aggregate_radar(db, scored)
        for q in scored:
            if q.problems:
                try:
                    weaknesses.extend(json.loads(q.problems))
                except json.JSONDecodeError:
                    pass
        if session.report_json:
            try:
                report = json.loads(session.report_json)
                weaknesses = report.get("weaknesses", []) or weaknesses
            except json.JSONDecodeError:
                pass
    else:
        sessions = await db.scalars(select(TrainingSession.id).where(TrainingSession.user_id == user.id))
        ids = list(sessions)
        if ids:
            rows = await db.scalars(
                select(SessionQuestion)
                .where(SessionQuestion.session_id.in_(ids), SessionQuestion.status == SQ_SCORED)
            )
            radar = aggregate_radar(db, list(rows))

    try:
        result = await generate_advice(
            db, radar=radar, weaknesses=weaknesses[:8], user_id=user.id, session_id=session_id
        )
        return ok(
            {
                "summary": result.summary,
                "plan": result.plan,
                "resources": result.resources,
                "radar": radar,
            },
            "学习建议已生成",
        )
    except Exception as exc:  # noqa: BLE001
        return {"code": 1, "msg": f"学习建议生成失败: {exc}", "data": None}


@router.get("/learning-plans")
async def list_learning_plans(
    page: int = 1,
    size: int = 10,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(LearningPlan).where(LearningPlan.user_id == user.id)
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(LearningPlan.id.desc()), page, size))
    items = [
        {"id": p.id, "title": p.title, "content": p.content, "session_id": p.session_id, "created_at": p.created_at}
        for p in rows
    ]
    return ok(as_page(total or 0, items, page, size))


@router.get("/study/advice/latest")
async def latest_advice(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    """最新一条学习计划（作为最近一次 AI 建议展示）。"""
    plan = await db.scalar(
        select(LearningPlan)
        .where(LearningPlan.user_id == user.id)
        .order_by(LearningPlan.id.desc())
        .limit(1)
    )
    if not plan:
        return ok(None)
    return ok({"title": plan.title, "content": plan.content, "created_at": plan.created_at})
