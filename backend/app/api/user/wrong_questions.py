from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_current_user, get_db, paginate
from app.models.training import SessionQuestion
from app.models.user import User
from app.models.wrong_question import WrongQuestion
from app.schemas.common import ok

router = APIRouter(prefix="/wrong-questions", tags=["错题本"])


def _wrong_dict(w: WrongQuestion) -> dict:
    return {
        "id": w.id,
        "session_question_id": w.session_question_id,
        "question_id": w.question_id,
        "question_text": w.question_text,
        "my_answer": w.my_answer,
        "score": float(w.score) if w.score is not None else None,
        "reason": w.reason,
        "review_count": w.review_count,
        "last_review_at": w.last_review_at,
        "created_at": w.created_at,
    }


@router.post("")
async def add_wrong_question(
    session_question_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """从训练会话题收藏错题。"""
    sq = await db.get(SessionQuestion, session_question_id)
    if not sq:
        raise HTTPException(status_code=404, detail="题目不存在")

    exists = await db.scalar(
        select(WrongQuestion).where(
            WrongQuestion.user_id == user.id, WrongQuestion.session_question_id == session_question_id
        )
    )
    if exists:
        return ok(_wrong_dict(exists), "已在错题本中")

    w = WrongQuestion(
        user_id=user.id,
        session_question_id=sq.id,
        question_id=sq.question_id,
        question_text=sq.question_text,
        my_answer=sq.answer_text,
        score=sq.score,
        reason=sq.problems,
    )
    db.add(w)
    await db.commit()
    await db.refresh(w)
    return ok(_wrong_dict(w), "已收藏到错题本")


@router.get("")
async def list_wrong_questions(
    page: int = 1,
    size: int = 10,
    keyword: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(WrongQuestion).where(WrongQuestion.user_id == user.id)
    if keyword:
        stmt = stmt.where(WrongQuestion.question_text.like(f"%{keyword}%"))
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(WrongQuestion.id.desc()), page, size))
    return ok(as_page(total or 0, [_wrong_dict(w) for w in rows], page, size))


@router.delete("/{wrong_id}")
async def remove_wrong_question(
    wrong_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    w = await db.get(WrongQuestion, wrong_id)
    if not w or w.user_id != user.id:
        raise HTTPException(status_code=404, detail="错题不存在")
    await db.delete(w)
    await db.commit()
    return ok(None, "已移除")


@router.post("/{wrong_id}/review")
async def review_wrong_question(
    wrong_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    w = await db.get(WrongQuestion, wrong_id)
    if not w or w.user_id != user.id:
        raise HTTPException(status_code=404, detail="错题不存在")
    w.review_count = (w.review_count or 0) + 1
    w.last_review_at = datetime.now()
    await db.commit()
    await db.refresh(w)
    return ok(_wrong_dict(w), "复盘打卡成功")


@router.get("/stats")
async def wrong_question_stats(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    total = await db.scalar(
        select(func.count()).select_from(WrongQuestion).where(WrongQuestion.user_id == user.id)
    )
    reviewed = await db.scalar(
        select(func.count())
        .select_from(WrongQuestion)
        .where(WrongQuestion.user_id == user.id, WrongQuestion.review_count > 0)
    )
    return ok(
        {
            "total": total or 0,
            "reviewed": reviewed or 0,
            "pending_review": (total or 0) - (reviewed or 0),
        }
    )
