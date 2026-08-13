from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_admin
from app.models.prompt_template import PromptTemplate
from app.models.user import User
from app.schemas.common import ok
from app.schemas.prompt import PromptCreate, PromptUpdate

router = APIRouter(prefix="/prompts", tags=["Prompt 模板"])


def _prompt_dict(t: PromptTemplate) -> dict:
    return {
        "id": t.id,
        "scene": t.scene,
        "name": t.name,
        "system_prompt": t.system_prompt,
        "user_template": t.user_template,
        "params": t.params,
        "version": t.version,
        "is_active": t.is_active,
        "updated_at": t.updated_at,
    }


@router.get("")
async def list_prompts(
    scene: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(PromptTemplate)
    if scene:
        stmt = stmt.where(PromptTemplate.scene == scene)
    rows = await db.scalars(stmt.order_by(PromptTemplate.scene, PromptTemplate.id.desc()))
    return ok([_prompt_dict(t) for t in rows])


@router.post("")
async def create_prompt(
    req: PromptCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    if req.is_active == 1:
        await _deactivate_scene(db, req.scene)
    t = PromptTemplate(
        scene=req.scene,
        name=req.name,
        system_prompt=req.system_prompt,
        user_template=req.user_template,
        params=req.params,
        is_active=req.is_active,
        version=1,
    )
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return ok(_prompt_dict(t), "创建成功")


@router.put("/{prompt_id}")
async def update_prompt(
    prompt_id: int, req: PromptUpdate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    t = await db.get(PromptTemplate, prompt_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    data = req.model_dump(exclude_unset=True)
    if data.get("is_active") == 1:
        await _deactivate_scene(db, t.scene)
    for k, v in data.items():
        setattr(t, k, v)
    await db.commit()
    await db.refresh(t)
    return ok(_prompt_dict(t), "更新成功")


@router.put("/{prompt_id}/activate")
async def activate_prompt(prompt_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    t = await db.get(PromptTemplate, prompt_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    await _deactivate_scene(db, t.scene)
    t.is_active = 1
    await db.commit()
    await db.refresh(t)
    return ok(_prompt_dict(t), "已启用（同场景其余模板自动停用）")


@router.delete("/{prompt_id}")
async def delete_prompt(prompt_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    t = await db.get(PromptTemplate, prompt_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    await db.delete(t)
    await db.commit()
    return ok(None, "删除成功")


async def _deactivate_scene(db: AsyncSession, scene: str) -> None:
    rows = await db.scalars(select(PromptTemplate).where(PromptTemplate.scene == scene))
    for t in rows:
        t.is_active = 0
    await db.flush()
