from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_current_user, get_db, paginate
from app.models.base import SESSION_FINISHED
from app.models.job import Job, TechDirection
from app.models.training import SessionQuestion, TrainingSession
from app.models.user import User
from app.schemas.common import ok
from app.services import training_service

router = APIRouter(prefix="/training", tags=["训练"])


@router.get("/jobs")
async def job_tree(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    """岗位 + 技术方向树（训练首页选择）。"""
    jobs = await db.scalars(select(Job).where(Job.status == 1).order_by(Job.sort_order, Job.id))
    result = []
    for j in jobs:
        dirs = await db.scalars(
            select(TechDirection).where(TechDirection.job_id == j.id, TechDirection.status == 1).order_by(TechDirection.sort_order)
        )
        result.append(
            {
                "id": j.id,
                "name": j.name,
                "description": j.description,
                "directions": [
                    {"id": d.id, "job_id": d.job_id, "name": d.name, "description": d.description}
                    for d in dirs
                ],
            }
        )
    return ok(result)


@router.post("/sessions")
async def create_training_session(
    job_id: int,
    direction_id: int | None = None,
    difficulty: int = 2,
    count: int = 3,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not 1 <= count <= 20:
        raise HTTPException(status_code=400, detail="题数需在 1-20 之间")
    try:
        session = await training_service.create_session(
            db, user=user, job_id=job_id, direction_id=direction_id, difficulty=difficulty, count=count
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return ok({"session": training_service.session_dict(session)}, "训练会话已创建")


@router.get("/sessions")
async def list_sessions(
    page: int = 1,
    size: int = 10,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(TrainingSession).where(TrainingSession.user_id == user.id)
    if status:
        stmt = stmt.where(TrainingSession.status == status)
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(TrainingSession.id.desc()), page, size))
    items = [training_service.session_dict(s) for s in rows]
    return ok(as_page(total or 0, items, page, size))


@router.get("/sessions/{session_id}")
async def session_detail(
    session_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    session = await _get_own_session(db, session_id, user)
    rows = await db.scalars(
        select(SessionQuestion)
        .where(SessionQuestion.session_id == session_id)
        .order_by(SessionQuestion.order_no)
    )
    questions = [training_service.question_dict(q) for q in rows]
    return ok({"session": training_service.session_dict(session), "questions": questions})


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    """删除会话：先清理关联数据（session_question 级联、错题、学习计划、双日志），避免外键约束。"""
    from app.models.learning_plan import LearningPlan
    from app.models.logs import AiCallLog, ToolCallLog
    from app.models.wrong_question import WrongQuestion

    session = await _get_own_session(db, session_id, user)

    sq_rows = await db.scalars(
        select(SessionQuestion.id).where(SessionQuestion.session_id == session_id)
    )
    sq_ids = list(sq_rows)

    # 引用会话题的错题
    if sq_ids:
        wq = await db.scalars(
            select(WrongQuestion).where(WrongQuestion.session_question_id.in_(sq_ids))
        )
        for w in wq:
            await db.delete(w)

    # 引用会话的学习计划
    plans = await db.scalars(select(LearningPlan).where(LearningPlan.session_id == session_id))
    for p in plans:
        await db.delete(p)

    # 双日志：tool_call_log 引用 ai_call_log_id，必须先删工具日志再删 AI 日志
    tool_logs = await db.scalars(select(ToolCallLog).where(ToolCallLog.session_id == session_id))
    for tl in tool_logs:
        await db.delete(tl)
    logs = await db.scalars(select(AiCallLog).where(AiCallLog.session_id == session_id))
    for l in logs:
        await db.delete(l)

    await db.delete(session)  # session_question 通过 CASCADE 删除
    await db.commit()
    return ok(None, "删除成功")


@router.get("/sessions/{session_id}/next-question")
async def next_question(
    session_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    session = await _get_own_session(db, session_id, user)
    q = await training_service.next_question(db, session)
    if not q:
        return ok(None, "本场训练已全部完成")
    return ok(training_service.question_dict(q, with_sensitive=False))


@router.post("/sessions/{session_id}/questions/{sq_id}/answer")
async def submit_answer(
    session_id: int,
    sq_id: int,
    answer: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    session = await _get_own_session(db, session_id, user)
    sq = await db.get(SessionQuestion, sq_id)
    if not sq or sq.session_id != session_id:
        raise HTTPException(status_code=404, detail="题目不存在")
    if sq.status not in ("PENDING", "ANSWERED", "FAILED"):
        raise HTTPException(status_code=400, detail=f"当前题目状态不允许作答({sq.status})")
    result = await training_service.submit_answer(db, session=session, sq=sq, answer=answer)
    if result.get("error"):
        return {"code": 1, "msg": f"作答已保存，但 AI 追问生成失败: {result['error']}", "data": result}
    return ok(result, "作答已保存")


@router.post("/sessions/{session_id}/questions/{sq_id}/follow-up")
async def submit_follow_up(
    session_id: int,
    sq_id: int,
    response: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    session = await _get_own_session(db, session_id, user)
    sq = await db.get(SessionQuestion, sq_id)
    if not sq or sq.session_id != session_id:
        raise HTTPException(status_code=404, detail="题目不存在")
    if sq.status not in ("FOLLOWUP_ASKED", "FOLLOWUP_ANSWERED", "FAILED"):
        raise HTTPException(status_code=400, detail=f"当前题目状态不允许提交追问回答({sq.status})")
    result = await training_service.submit_follow_up(db, session=session, sq=sq, response=response)
    if result.get("error"):
        return {"code": 1, "msg": f"追问回答已保存，但 AI 评分失败: {result['error']}", "data": result}
    return ok(result, "评分完成")


@router.post("/sessions/{session_id}/finish")
async def finish_session(
    session_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    session = await _get_own_session(db, session_id, user)
    if session.status == SESSION_FINISHED:
        return ok({"already_finished": True}, "本场报告已生成")
    result = await training_service.finish_session(db, session=session)
    if result.get("error"):
        return {"code": 1, "msg": f"整场报告生成失败: {result['error']}", "data": result}
    return ok(result, "报告已生成")


@router.get("/sessions/{session_id}/report")
async def get_report(
    session_id: int, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    session = await _get_own_session(db, session_id, user)
    return ok(
        {
            "session": training_service.session_dict(session),
            "report": json_loads(session.report_json) if session.report_json else None,
            "radar": json_loads(session.radar_json) if session.radar_json else None,
        }
    )


def json_loads(s: str):
    import json

    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return None


async def _get_own_session(db: AsyncSession, session_id: int, user: User) -> TrainingSession:
    session = await db.get(TrainingSession, session_id)
    if not session or session.user_id != user.id:
        raise HTTPException(status_code=404, detail="训练会话不存在")
    return session
