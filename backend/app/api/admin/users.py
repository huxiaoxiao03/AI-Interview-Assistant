from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import as_page, get_db, paginate, require_admin
from app.models.user import User
from app.schemas.common import ok
from app.schemas.auth import RegisterReq
from app.services.auth_service import hash_password

router = APIRouter(prefix="/users", tags=["用户管理"])


def _user_dict(u: User) -> dict:
    return {
        "id": u.id,
        "username": u.username,
        "nickname": u.nickname,
        "email": u.email,
        "avatar": u.avatar,
        "role": u.role,
        "status": u.status,
        "last_login_at": u.last_login_at,
        "created_at": u.created_at,
    }


@router.get("")
async def list_users(
    page: int = 1,
    size: int = 10,
    keyword: str | None = None,
    status: int | None = None,
    role: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(User)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(User.username.like(like), User.nickname.like(like), User.email.like(like)))
    if status is not None:
        stmt = stmt.where(User.status == status)
    if role:
        stmt = stmt.where(User.role == role)

    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(paginate(stmt.order_by(User.id.desc()), page, size))
    items = [_user_dict(u) for u in rows]
    return ok(as_page(total or 0, items, page, size))


@router.post("")
async def create_user(req: RegisterReq, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    exists = await db.scalar(select(User).where(User.username == req.username))
    if exists:
        return {"code": 1, "msg": "用户名已存在", "data": None}
    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        nickname=req.nickname or req.username,
        email=req.email,
        role="user",
        status=1,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return ok(_user_dict(user), "创建成功")


@router.put("/{user_id}")
async def update_user(
    user_id: int,
    nickname: str | None = None,
    email: str | None = None,
    role: str | None = None,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if nickname is not None:
        user.nickname = nickname
    if email is not None:
        user.email = email
    if role is not None:
        user.role = role
    await db.commit()
    await db.refresh(user)
    return ok(_user_dict(user), "更新成功")


@router.put("/{user_id}/status")
async def update_user_status(
    user_id: int, status: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = 1 if status == 1 else 0
    await db.commit()
    return ok(None, "操作成功")


@router.put("/{user_id}/reset-password")
async def reset_password(
    user_id: int,
    new_password: str,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.password_hash = hash_password(new_password)
    await db.commit()
    return ok(None, "密码已重置")
