from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_db, paginate, require_admin
from app.models.logs import ToolCallLog
from app.models.user import User
from app.schemas.common import ok

router = APIRouter(prefix="/tool-logs", tags=["工具调用日志"])


def _log_dict(t: ToolCallLog) -> dict:
    return {
        "id": t.id,
        "user_id": t.user_id,
        "session_id": t.session_id,
        "ai_call_log_id": t.ai_call_log_id,
        "tool_name": t.tool_name,
        "arguments": t.arguments,
        "result": t.result,
        "success": t.success,
        "error_message": t.error_message,
        "latency_ms": t.latency_ms,
        "created_at": t.created_at,
    }


@router.get("")
async def list_tool_logs(
    page: int = 1,
    size: int = 10,
    tool_name: str | None = None,
    success: int | None = None,
    session_id: int | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ToolCallLog)
    if tool_name:
        stmt = stmt.where(ToolCallLog.tool_name == tool_name)
    if success is not None:
        stmt = stmt.where(ToolCallLog.success == success)
    if session_id:
        stmt = stmt.where(ToolCallLog.session_id == session_id)
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(ToolCallLog.id.desc()), page, size))
    return ok(as_page(total or 0, [_log_dict(t) for t in rows], page, size))


@router.get("/stats")
async def tool_log_stats(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    rows = await db.execute(
        select(
            ToolCallLog.tool_name,
            func.count(),
            func.sum(case_success()),
            func.coalesce(func.avg(ToolCallLog.latency_ms), 0),
        )
        .group_by(ToolCallLog.tool_name)
        .order_by(func.count().desc())
    )
    items = [
        {"tool_name": r[0], "count": r[1], "success": r[2] or 0, "avg_latency_ms": round(float(r[3]), 1)}
        for r in rows.all()
    ]
    return ok(items)


def case_success():
    from sqlalchemy import case

    return case((ToolCallLog.success == 1, 1), else_=0)
