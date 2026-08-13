from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_db, paginate, require_admin
from app.models.logs import AiCallLog
from app.models.user import User
from app.schemas.common import ok

router = APIRouter(prefix="/ai-logs", tags=["AI 调用日志"])


def _log_dict(l: AiCallLog) -> dict:
    return {
        "id": l.id,
        "user_id": l.user_id,
        "session_id": l.session_id,
        "model_config_id": l.model_config_id,
        "model_name": l.model_name,
        "scene": l.scene,
        "prompt_tokens": l.prompt_tokens,
        "completion_tokens": l.completion_tokens,
        "total_tokens": l.total_tokens,
        "latency_ms": l.latency_ms,
        "success": l.success,
        "error_message": l.error_message,
        "has_tool_calls": l.has_tool_calls,
        "created_at": l.created_at,
    }


def _build_stmt(
    user_id: int | None,
    model_name: str | None,
    scene: str | None,
    success: int | None,
    start: datetime | None,
    end: datetime | None,
    has_tool_calls: int | None,
):
    stmt = select(AiCallLog)
    if user_id:
        stmt = stmt.where(AiCallLog.user_id == user_id)
    if model_name:
        stmt = stmt.where(AiCallLog.model_name == model_name)
    if scene:
        stmt = stmt.where(AiCallLog.scene == scene)
    if success is not None:
        stmt = stmt.where(AiCallLog.success == success)
    if start:
        stmt = stmt.where(AiCallLog.created_at >= start)
    if end:
        stmt = stmt.where(AiCallLog.created_at <= end)
    if has_tool_calls is not None:
        stmt = stmt.where(AiCallLog.has_tool_calls == has_tool_calls)
    return stmt


@router.get("")
async def list_ai_logs(
    page: int = 1,
    size: int = 10,
    user_id: int | None = None,
    model_name: str | None = None,
    scene: str | None = None,
    success: int | None = None,
    has_tool_calls: int | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = _build_stmt(user_id, model_name, scene, success, start, end, has_tool_calls)
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(AiCallLog.id.desc()), page, size))
    return ok(as_page(total or 0, [_log_dict(l) for l in rows], page, size))


@router.get("/{log_id}")
async def ai_log_detail(log_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    l = await db.get(AiCallLog, log_id)
    if not l:
        return {"code": 1, "msg": "日志不存在", "data": None}
    data = _log_dict(l)
    data["request_snapshot"] = l.request_snapshot
    data["response_snapshot"] = l.response_snapshot
    return ok(data)


@router.get("/stats/overview")
async def ai_log_overview(
    start: datetime | None = None,
    end: datetime | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = _build_stmt(None, None, None, None, start, end, None)
    total = await db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    success = await db.scalar(
        select(func.count()).select_from(stmt.where(AiCallLog.success == 1).subquery())
    ) or 0
    tokens = await db.scalar(select(func.coalesce(func.sum(AiCallLog.total_tokens), 0)).select_from(stmt.subquery())) or 0
    avg_latency = await db.scalar(
        select(func.coalesce(func.avg(AiCallLog.latency_ms), 0)).select_from(stmt.subquery())
    ) or 0
    tool_calls = await db.scalar(
        select(func.count()).select_from(stmt.where(AiCallLog.has_tool_calls == 1).subquery())
    ) or 0
    return ok(
        {
            "total": total,
            "success": success,
            "fail": total - success,
            "success_rate": round(success / total * 100, 1) if total else 0,
            "total_tokens": int(tokens),
            "avg_latency_ms": round(float(avg_latency), 1),
            "tool_call_count": tool_calls,
        }
    )


@router.get("/stats/trend")
async def ai_log_trend(
    range: str = "hour",
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """按小时/天聚合调用量与 token。"""
    if range == "day":
        expr = func.date_format(AiCallLog.created_at, "%Y-%m-%d")
    else:
        expr = func.date_format(AiCallLog.created_at, "%Y-%m-%d %H:00")
    rows = await db.execute(
        select(expr.label("bucket"), func.count(), func.coalesce(func.sum(AiCallLog.total_tokens), 0))
        .group_by(expr)
        .order_by(expr.desc())
        .limit(48)
    )
    items = [
        {"bucket": str(r[0]), "count": r[1], "tokens": int(r[2])}
        for r in rows.all()
    ]
    items.reverse()
    return ok(items)


@router.get("/stats/by-model")
async def ai_log_by_model(
    start: datetime | None = None,
    end: datetime | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = _build_stmt(None, None, None, None, start, end, None)
    rows = await db.execute(
        select(
            AiCallLog.model_name,
            func.count(),
            func.coalesce(func.sum(AiCallLog.total_tokens), 0),
            func.coalesce(func.avg(AiCallLog.latency_ms), 0),
            func.sum(case((AiCallLog.success == 1, 1), else_=0)),
        )
        .group_by(AiCallLog.model_name)
        .order_by(func.count().desc())
    )
    items = [
        {
            "model_name": r[0],
            "count": r[1],
            "tokens": int(r[2]),
            "avg_latency_ms": round(float(r[3]), 1),
            "success": r[4] or 0,
        }
        for r in rows.all()
    ]
    return ok(items)
