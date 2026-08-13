import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.base import SQ_SCORED
from app.models.training import SessionQuestion, TrainingSession
from app.models.user import User
from app.schemas.common import ok
from app.services.training_service import aggregate_radar

router = APIRouter(prefix="/stats", tags=["统计"])


@router.get("/radar")
async def radar(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    """能力雷达：历史所有已评分题 ability 聚合。"""
    sessions = await db.scalars(
        select(TrainingSession.id).where(TrainingSession.user_id == user.id)
    )
    session_ids = list(sessions)
    if not session_ids:
        return ok({"radar": {k: 0 for k in ["knowledge", "depth", "expression", "logic", "expansion"]}, "count": 0})
    questions = await db.scalars(
        select(SessionQuestion).where(
            SessionQuestion.session_id.in_(session_ids), SessionQuestion.status == SQ_SCORED
        )
    )
    radar_map = aggregate_radar(db, list(questions))
    return ok({"radar": radar_map, "count": len(list(questions))})
