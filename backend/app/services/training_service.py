"""训练流程编排：抽题 → 建会话 → 答题 → 动态追问 → 结构化评分 → 整场报告。

状态机：
  training_session:  CREATED → IN_PROGRESS → FINISHED
  session_question:  PENDING → ANSWERED → FOLLOWUP_ASKED → FOLLOWUP_ANSWERED → SCORED / FAILED
"""

import json
import logging
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import (
    DIFFICULTY_LABELS,
    SESSION_CREATED,
    SESSION_FINISHED,
    SESSION_IN_PROGRESS,
    SQ_ANSWERED,
    SQ_FAILED,
    SQ_FOLLOWUP_ANSWERED,
    SQ_FOLLOWUP_ASKED,
    SQ_PENDING,
    SQ_SCORED,
)
from app.models.job import Job, TechDirection
from app.models.question import Question
from app.models.training import SessionQuestion, TrainingSession
from app.models.user import User
from app.services.ai.scenarios.follow_up import follow_up
from app.services.ai.scenarios.report import generate_report
from app.services.ai.scenarios.score import score_question

logger = logging.getLogger("interview_assistant.training")


# ---------- 抽题 ----------

async def draw_questions(
    db: AsyncSession,
    *,
    job_id: int,
    direction_id: int | None,
    difficulty: int,
    count: int,
) -> list[Question]:
    stmt = select(Question).where(Question.job_id == job_id, Question.status == 1)
    if direction_id:
        stmt = stmt.where(Question.direction_id == direction_id)
    if difficulty:
        stmt = stmt.where(Question.difficulty == difficulty)
    rows = await db.scalars(stmt.order_by(Question.hit_count.asc(), Question.id.desc()).limit(count))
    questions = list(rows)

    # 数量不足时放宽：同岗位下其他方向/难度补齐
    if len(questions) < count:
        fallback = select(Question).where(
            Question.job_id == job_id,
            Question.status == 1,
            Question.id.not_in([q.id for q in questions]) if questions else True,
        ).order_by(Question.hit_count.asc(), Question.id.desc())
        extra = list(await db.scalars(fallback.limit(count - len(questions))))
        questions.extend(extra)

    for q in questions:
        q.hit_count = (q.hit_count or 0) + 1
    return questions


# ---------- 会话 ----------

async def create_session(
    db: AsyncSession,
    *,
    user: User,
    job_id: int,
    direction_id: int | None,
    difficulty: int,
    count: int,
) -> TrainingSession:
    job = await db.get(Job, job_id)
    if not job:
        raise ValueError("岗位不存在")
    direction = await db.get(TechDirection, direction_id) if direction_id else None

    questions = await draw_questions(db, job_id=job_id, direction_id=direction_id, difficulty=difficulty, count=count)

    session = TrainingSession(
        user_id=user.id,
        job_id=job_id,
        direction_id=direction_id,
        difficulty=difficulty,
        title=f"{job.name} · {direction.name if direction else '通用'}",
        status=SESSION_IN_PROGRESS,
        total_count=len(questions),
        started_at=datetime.now(),
    )
    db.add(session)
    await db.flush()

    for i, q in enumerate(questions, start=1):
        db.add(
            SessionQuestion(
                session_id=session.id,
                question_id=q.id,
                question_text=q.title,
                question_type=q.type,
                difficulty=q.difficulty,
                order_no=i,
                status=SQ_PENDING,
            )
        )
    await db.commit()
    await db.refresh(session)
    return session


def session_dict(s: TrainingSession) -> dict:
    return {
        "id": s.id,
        "title": s.title,
        "job_id": s.job_id,
        "direction_id": s.direction_id,
        "difficulty": s.difficulty,
        "difficulty_label": DIFFICULTY_LABELS.get(s.difficulty, ""),
        "status": s.status,
        "total_count": s.total_count,
        "answered_count": s.answered_count,
        "overall_score": float(s.overall_score) if s.overall_score is not None else None,
        "grade": s.grade,
        "started_at": s.started_at,
        "finished_at": s.finished_at,
        "created_at": s.created_at,
    }


def question_dict(q: SessionQuestion, *, with_sensitive: bool = True) -> dict:
    """会话题详情（with_sensitive=False 时隐藏参考答案，用于答题前）。"""
    data = {
        "id": q.id,
        "order_no": q.order_no,
        "question_text": q.question_text,
        "question_type": q.question_type,
        "difficulty": q.difficulty,
        "difficulty_label": DIFFICULTY_LABELS.get(q.difficulty, ""),
        "status": q.status,
        "score": float(q.score) if q.score is not None else None,
        "score_grade": q.score_grade,
        "strengths": json.loads(q.strengths) if q.strengths else None,
        "problems": json.loads(q.problems) if q.problems else None,
        "suggestions": json.loads(q.suggestions) if q.suggestions else None,
        "ability": json.loads(q.ability_json) if q.ability_json else None,
    }
    if with_sensitive:
        data.update(
            {
                "answer_text": q.answer_text,
                "follow_up_text": q.follow_up_text,
                "follow_up_answer": q.follow_up_answer,
                "follow_up_intent": q.follow_up_intent,
                "follow_up_response": q.follow_up_response,
            }
        )
    return data


# ---------- 取下一题（断点续训） ----------

async def next_question(db: AsyncSession, session: TrainingSession) -> SessionQuestion | None:
    rows = await db.scalars(
        select(SessionQuestion)
        .where(SessionQuestion.session_id == session.id)
        .order_by(SessionQuestion.order_no)
    )
    for q in rows:
        if q.status in (SQ_PENDING, SQ_ANSWERED, SQ_FOLLOWUP_ASKED, SQ_FOLLOWUP_ANSWERED, SQ_FAILED):
            return q
    return None


# ---------- 答题 → 追问 ----------

async def submit_answer(
    db: AsyncSession,
    *,
    session: TrainingSession,
    sq: SessionQuestion,
    answer: str,
) -> dict:
    """保存用户作答并生成 AI 动态追问。用户输入先落库，AI 失败不丢作答。"""
    sq.answer_text = answer
    sq.status = SQ_ANSWERED
    if session.status == SESSION_CREATED:
        session.status = SESSION_IN_PROGRESS
    await db.commit()

    try:
        result = await follow_up(
            db,
            question=sq.question_text,
            answer=answer,
            difficulty=sq.difficulty,
            user_id=session.user_id,
            session_id=session.id,
        )
        sq.follow_up_text = result.follow_up or ""
        sq.follow_up_answer = result.reference_answer or ""
        sq.follow_up_intent = result.intent or ""
        sq.status = SQ_FOLLOWUP_ASKED
        await db.commit()
        return {
            "status": sq.status,
            "follow_up_text": sq.follow_up_text,
            "follow_up_answer": sq.follow_up_answer,
            "follow_up_intent": sq.follow_up_intent,
        }
    except Exception as exc:  # noqa: BLE001 —— AI 追问失败，保留作答
        logger.warning("追问生成失败 sq=%s err=%s", sq.id, exc)
        sq.status = SQ_FAILED
        await db.commit()
        return {"status": sq.status, "error": str(exc)}


# ---------- 追问回答 → 评分 ----------

async def submit_follow_up(
    db: AsyncSession,
    *,
    session: TrainingSession,
    sq: SessionQuestion,
    response: str,
) -> dict:
    """保存追问回答并触发单题结构化评分，分字段落库。"""
    sq.follow_up_response = response
    sq.status = SQ_FOLLOWUP_ANSWERED
    await db.commit()

    try:
        result = await score_question(
            db,
            question=sq.question_text,
            answer=sq.answer_text or "",
            follow_up=sq.follow_up_text or "",
            follow_up_response=response,
            difficulty=sq.difficulty,
            user_id=session.user_id,
            session_id=session.id,
        )
        sq.score = Decimal(result.score)
        sq.score_grade = result.grade
        sq.strengths = json.dumps(result.strengths, ensure_ascii=False)
        sq.problems = json.dumps(result.problems, ensure_ascii=False)
        sq.suggestions = json.dumps(result.suggestions, ensure_ascii=False)
        sq.ability_json = json.dumps(result.ability, ensure_ascii=False)
        sq.score_json = result.model_dump_json()
        sq.status = SQ_SCORED
        session.answered_count = (session.answered_count or 0) + 1
        await db.commit()
        return {"status": sq.status, "score_result": question_dict(sq)}
    except Exception as exc:  # noqa: BLE001 —— AI 评分失败，保留追问回答
        logger.warning("评分失败 sq=%s err=%s", sq.id, exc)
        sq.status = SQ_FAILED
        await db.commit()
        return {"status": sq.status, "error": str(exc)}


# ---------- 能力雷达聚合 ----------

def aggregate_radar(db: AsyncSession, questions: list[SessionQuestion]) -> dict[str, int]:
    """对各题 ability_json 按维度求平均。"""
    keys = ["knowledge", "depth", "expression", "logic", "expansion"]
    sums: dict[str, int] = {k: 0 for k in keys}
    counted = 0
    for q in questions:
        if not q.ability_json:
            continue
        try:
            ability = json.loads(q.ability_json)
        except json.JSONDecodeError:
            continue
        counted += 1
        for k in keys:
            sums[k] += int(ability.get(k, 0) or 0)
    if counted == 0:
        return {k: 0 for k in keys}
    return {k: round(sums[k] / counted) for k in keys}


# ---------- 整场报告 ----------

async def finish_session(db: AsyncSession, *, session: TrainingSession) -> dict:
    """聚合评分 → 生成整场报告（可触发 save_learning_plan 工具）→ FINISHED。"""
    rows = await db.scalars(
        select(SessionQuestion)
        .where(SessionQuestion.session_id == session.id)
        .order_by(SessionQuestion.order_no)
    )
    questions = list(rows)
    scored = [q for q in questions if q.status == SQ_SCORED and q.score is not None]

    radar = aggregate_radar(db, scored)
    questions_summary = [
        {
            "order": q.order_no,
            "question": q.question_text,
            "answer": q.answer_text,
            "score": float(q.score) if q.score is not None else None,
            "grade": q.score_grade,
        }
        for q in scored
    ]

    job = await db.get(Job, session.job_id)
    direction = await db.get(TechDirection, session.direction_id) if session.direction_id else None

    try:
        result = await generate_report(
            db,
            job=job.name if job else "",
            direction=direction.name if direction else "通用",
            difficulty=session.difficulty,
            questions_summary=questions_summary,
            radar=radar,
            user_id=session.user_id,
            session_id=session.id,
        )
        session.overall_score = Decimal(result.overall_score)
        session.grade = result.grade
        session.report_json = result.model_dump_json()
        session.radar_json = json.dumps(radar, ensure_ascii=False)
        session.status = SESSION_FINISHED
        session.finished_at = datetime.now()
        await db.commit()
        return {
            "overall_score": float(session.overall_score),
            "grade": session.grade,
            "radar": radar,
            "report": json.loads(session.report_json),
        }
    except Exception as exc:  # noqa: BLE001 —— AI 报告失败，会话保持进行中
        logger.warning("整场报告失败 session=%s err=%s", session.id, exc)
        await db.commit()
        return {"error": str(exc)}
