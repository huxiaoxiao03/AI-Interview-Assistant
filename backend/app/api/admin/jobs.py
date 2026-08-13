from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_admin
from app.models.job import Job, TechDirection
from app.models.user import User
from app.schemas.common import ok

router = APIRouter(prefix="", tags=["岗位与方向"])


def _job_dict(j: Job) -> dict:
    return {"id": j.id, "name": j.name, "description": j.description, "sort_order": j.sort_order, "status": j.status}


def _dir_dict(d: TechDirection) -> dict:
    return {"id": d.id, "job_id": d.job_id, "name": d.name, "description": d.description, "sort_order": d.sort_order, "status": d.status}


# ---------- 岗位 ----------

@router.get("/jobs")
async def list_jobs(
    keyword: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Job)
    if keyword:
        stmt = stmt.where(Job.name.like(f"%{keyword}%"))
    stmt = stmt.order_by(Job.sort_order, Job.id)
    rows = await db.scalars(stmt)
    return ok([_job_dict(j) for j in rows])


@router.post("/jobs")
async def create_job(
    name: str, description: str | None = None,
    admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db),
):
    if await db.scalar(select(Job).where(Job.name == name)):
        return {"code": 1, "msg": "岗位已存在", "data": None}
    job = Job(name=name, description=description)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return ok(_job_dict(job), "创建成功")


@router.put("/jobs/{job_id}")
async def update_job(
    job_id: int, name: str | None = None, description: str | None = None, sort_order: int | None = None,
    admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db),
):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="岗位不存在")
    if name is not None:
        job.name = name
    if description is not None:
        job.description = description
    if sort_order is not None:
        job.sort_order = sort_order
    await db.commit()
    await db.refresh(job)
    return ok(_job_dict(job), "更新成功")


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="岗位不存在")
    await db.delete(job)
    await db.commit()
    return ok(None, "删除成功")


# ---------- 技术方向 ----------

@router.get("/jobs/{job_id}/directions")
async def list_directions(job_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(
        select(TechDirection).where(TechDirection.job_id == job_id).order_by(TechDirection.sort_order, TechDirection.id)
    )
    return ok([_dir_dict(d) for d in rows])


@router.post("/directions")
async def create_direction(
    job_id: int, name: str, description: str | None = None,
    admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db),
):
    if not await db.get(Job, job_id):
        raise HTTPException(status_code=404, detail="岗位不存在")
    d = TechDirection(job_id=job_id, name=name, description=description)
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return ok(_dir_dict(d), "创建成功")


@router.put("/directions/{dir_id}")
async def update_direction(
    dir_id: int, name: str | None = None, description: str | None = None, sort_order: int | None = None,
    admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db),
):
    d = await db.get(TechDirection, dir_id)
    if not d:
        raise HTTPException(status_code=404, detail="方向不存在")
    if name is not None:
        d.name = name
    if description is not None:
        d.description = description
    if sort_order is not None:
        d.sort_order = sort_order
    await db.commit()
    await db.refresh(d)
    return ok(_dir_dict(d), "更新成功")


@router.delete("/directions/{dir_id}")
async def delete_direction(dir_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    d = await db.get(TechDirection, dir_id)
    if not d:
        raise HTTPException(status_code=404, detail="方向不存在")
    await db.delete(d)
    await db.commit()
    return ok(None, "删除成功")
