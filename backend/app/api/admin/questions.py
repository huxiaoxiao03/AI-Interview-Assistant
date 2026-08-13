from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_db, paginate, require_admin
from app.models.job import Job, TechDirection
from app.models.question import Question, SOURCE_AI, SOURCE_MANUAL
from app.models.user import User
from app.schemas.common import ok

router = APIRouter(prefix="/questions", tags=["题库管理"])


def _question_dict(q: Question) -> dict:
    return {
        "id": q.id,
        "job_id": q.job_id,
        "direction_id": q.direction_id,
        "difficulty": q.difficulty,
        "type": q.type,
        "title": q.title,
        "answer": q.answer,
        "analysis": q.analysis,
        "keywords": q.keywords,
        "source": q.source,
        "status": q.status,
        "hit_count": q.hit_count,
        "created_at": q.created_at,
    }


@router.get("")
async def list_questions(
    page: int = 1,
    size: int = 10,
    jobId: int | None = None,
    directionId: int | None = None,
    difficulty: int | None = None,
    type: str | None = None,
    source: int | None = None,
    status: int | None = None,
    keyword: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Question)
    if jobId:
        stmt = stmt.where(Question.job_id == jobId)
    if directionId:
        stmt = stmt.where(Question.direction_id == directionId)
    if difficulty:
        stmt = stmt.where(Question.difficulty == difficulty)
    if type:
        stmt = stmt.where(Question.type == type)
    if source is not None:
        stmt = stmt.where(Question.source == source)
    if status is not None:
        stmt = stmt.where(Question.status == status)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(Question.title.like(like), Question.answer.like(like), Question.keywords.like(like)))

    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(Question.id.desc()), page, size))
    return ok(as_page(total or 0, [_question_dict(q) for q in rows], page, size))


@router.get("/{question_id}")
async def get_question(question_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    return ok(_question_dict(q))


@router.post("")
async def create_question(
    job_id: int,
    title: str,
    direction_id: int | None = None,
    difficulty: int = 2,
    type: str = "THEORY",
    answer: str | None = None,
    analysis: str | None = None,
    keywords: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    if not await db.get(Job, job_id):
        raise HTTPException(status_code=404, detail="岗位不存在")
    q = Question(
        job_id=job_id,
        direction_id=direction_id,
        difficulty=difficulty,
        type=type,
        title=title,
        answer=answer,
        analysis=analysis,
        keywords=keywords,
        source=SOURCE_MANUAL,
        created_by=admin.id,
        status=1,
    )
    db.add(q)
    await db.commit()
    await db.refresh(q)
    return ok(_question_dict(q), "创建成功")


@router.put("/{question_id}")
async def update_question(
    question_id: int,
    job_id: int | None = None,
    direction_id: int | None = None,
    difficulty: int | None = None,
    type: str | None = None,
    title: str | None = None,
    answer: str | None = None,
    analysis: str | None = None,
    keywords: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    if job_id is not None:
        q.job_id = job_id
    if direction_id is not None:
        q.direction_id = direction_id
    if difficulty is not None:
        q.difficulty = difficulty
    if type is not None:
        q.type = type
    if title is not None:
        q.title = title
    if answer is not None:
        q.answer = answer
    if analysis is not None:
        q.analysis = analysis
    if keywords is not None:
        q.keywords = keywords
    await db.commit()
    await db.refresh(q)
    return ok(_question_dict(q), "更新成功")


@router.delete("/{question_id}")
async def delete_question(question_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    await db.delete(q)
    await db.commit()
    return ok(None, "删除成功")


@router.put("/{question_id}/status")
async def update_question_status(
    question_id: int, status: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    q.status = 1 if status == 1 else 0
    await db.commit()
    return ok(None, "操作成功")


@router.post("/batch")
async def batch_create(
    items: list[dict],
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """批量导入：[{job_id, title, direction_id?, difficulty?, type?, answer?, analysis?, keywords?}]"""
    created = 0
    for it in items:
        if not it.get("title"):
            continue
        q = Question(
            job_id=it["job_id"],
            direction_id=it.get("direction_id"),
            difficulty=it.get("difficulty", 2),
            type=it.get("type", "THEORY"),
            title=it["title"],
            answer=it.get("answer"),
            analysis=it.get("analysis"),
            keywords=it.get("keywords"),
            source=SOURCE_MANUAL,
            created_by=admin.id,
            status=1,
        )
        db.add(q)
        created += 1
    await db.commit()
    return ok({"created": created}, "批量导入成功")


@router.post("/ai-generate")
async def ai_generate_questions(
    job_id: int,
    direction_id: int | None = None,
    difficulty: int = 2,
    count: int = 5,
    topics: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """AI 辅助生成题目：返回草稿，由管理端确认后调用批量导入落库。"""
    from app.services.ai.scenarios import question_gen

    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="岗位不存在")
    direction = await db.get(TechDirection, direction_id) if direction_id else None
    result = await question_gen.generate(
        db=db,
        job_name=job.name,
        direction_name=direction.name if direction else "通用",
        difficulty=difficulty,
        count=min(count, 10),
        topics=topics,
        user_id=admin.id,
    )
    return ok(result)
