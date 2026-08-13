from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_admin
from app.models.model_config import AiModelConfig
from app.models.user import User
from app.schemas.common import ok
from app.schemas.model_config import AiModelCreate, AiModelUpdate, mask_api_key
from app.services.ai.client import invalidate_client

router = APIRouter(prefix="/models", tags=["AI 模型配置"])


def _model_dict(m: AiModelConfig, show_key: bool = False) -> dict:
    return {
        "id": m.id,
        "name": m.name,
        "provider": m.provider,
        "base_url": m.base_url,
        "api_key": m.api_key if show_key else mask_api_key(m.api_key),
        "model_name": m.model_name,
        "max_tokens": m.max_tokens,
        "temperature": str(m.temperature),
        "timeout_sec": m.timeout_sec,
        "is_default": m.is_default,
        "status": m.status,
        "remark": m.remark,
        "created_at": m.created_at,
    }


@router.get("")
async def list_models(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(select(AiModelConfig).order_by(AiModelConfig.id.desc()))
    return ok([_model_dict(m) for m in rows])


@router.post("")
async def create_model(
    req: AiModelCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    if req.is_default == 1:
        await _clear_default(db)
    m = AiModelConfig(**req.model_dump())
    db.add(m)
    await db.commit()
    await db.refresh(m)
    return ok(_model_dict(m), "创建成功")


@router.put("/{model_id}")
async def update_model(
    model_id: int, req: AiModelUpdate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    m = await db.get(AiModelConfig, model_id)
    if not m:
        raise HTTPException(status_code=404, detail="模型配置不存在")
    data = req.model_dump(exclude_unset=True)
    if data.get("is_default") == 1:
        await _clear_default(db)
    for k, v in data.items():
        if k == "api_key" and not v:
            continue
        setattr(m, k, v)
    await db.commit()
    invalidate_client(m.id)
    await db.refresh(m)
    return ok(_model_dict(m), "更新成功")


@router.delete("/{model_id}")
async def delete_model(model_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    m = await db.get(AiModelConfig, model_id)
    if not m:
        raise HTTPException(status_code=404, detail="模型配置不存在")
    await db.delete(m)
    await db.commit()
    invalidate_client(model_id)
    return ok(None, "删除成功")


@router.put("/{model_id}/default")
async def set_default(model_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    m = await db.get(AiModelConfig, model_id)
    if not m:
        raise HTTPException(status_code=404, detail="模型配置不存在")
    await _clear_default(db)
    m.is_default = 1
    await db.commit()
    return ok(None, "已设为默认模型")


@router.post("/{model_id}/test")
async def test_model(model_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    """连通性测试：最小请求 + 计时 + 写 AI 日志。"""
    from app.models.base import SCENE_MODEL_TEST
    from app.services.ai.chat import ChatService, get_active_template
    from app.services.ai.scenarios.models import ModelTestResult

    m = await db.get(AiModelConfig, model_id)
    if not m:
        raise HTTPException(status_code=404, detail="模型配置不存在")

    try:
        svc = ChatService(db)
        template = await get_active_template(db, SCENE_MODEL_TEST)
        result = await svc.chat(
            scene=SCENE_MODEL_TEST,
            template=template,
            template_vars={},
            model_config_id=m.id,
            result_model=ModelTestResult,
            user_id=admin.id,
        )
        return ok({"message": result.message, "model_name": m.model_name}, "连通性测试成功")
    except Exception as exc:  # noqa: BLE001 —— 测试失败也通过日志记录
        return {"code": 1, "msg": f"连通性测试失败: {exc}", "data": {"model_name": m.model_name}}


async def _clear_default(db: AsyncSession) -> None:
    rows = await db.scalars(select(AiModelConfig).where(AiModelConfig.is_default == 1))
    for m in rows:
        m.is_default = 0
    await db.flush()
