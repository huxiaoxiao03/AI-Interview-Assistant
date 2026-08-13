from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User, ROLE_USER
from app.schemas.auth import (
    ChangePasswordReq,
    LoginReq,
    LoginResp,
    RegisterReq,
    UpdateProfileReq,
    UserOut,
)
from app.schemas.common import fail, ok
from app.services.auth_service import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["认证"])


def _user_dict(u: User) -> dict:
    return {
        "id": u.id,
        "username": u.username,
        "nickname": u.nickname,
        "email": u.email,
        "avatar": u.avatar,
        "role": u.role,
        "status": u.status,
        "created_at": u.created_at,
    }


@router.post("/register")
async def register(req: RegisterReq, db: AsyncSession = Depends(get_db)):
    exists = await db.scalar(select(User).where(User.username == req.username))
    if exists:
        return fail("用户名已存在")

    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        nickname=req.nickname or req.username,
        email=req.email,
        role=ROLE_USER,
        status=1,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return ok(_user_dict(user), "注册成功")


@router.post("/login")
async def login(req: LoginReq, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.username == req.username))
    if not user or not verify_password(req.password, user.password_hash):
        return fail("用户名或密码错误")
    if user.status != 1:
        return fail("账号已被禁用")

    user.last_login_at = datetime.now()
    await db.commit()

    token = create_token(user.id, user.username, user.role)
    return ok(LoginResp(token=token, user=_user_dict(user)).model_dump(), "登录成功")


@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return ok(_user_dict(user))


@router.put("/me")
async def update_profile(
    req: UpdateProfileReq, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    if req.nickname is not None:
        user.nickname = req.nickname
    if req.email is not None:
        user.email = req.email
    if req.avatar is not None:
        user.avatar = req.avatar
    await db.commit()
    await db.refresh(user)
    return ok(_user_dict(user), "更新成功")


@router.put("/me/password")
async def change_password(
    req: ChangePasswordReq, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    if not verify_password(req.old_password, user.password_hash):
        return fail("原密码错误")
    user.password_hash = hash_password(req.new_password)
    await db.commit()
    return ok(None, "密码修改成功")
