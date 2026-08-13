from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class RegisterReq(BaseModel):
    username: str = Field(min_length=3, max_length=32, description="登录名")
    password: str = Field(min_length=6, max_length=64, description="密码")
    nickname: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None


class LoginReq(BaseModel):
    username: str
    password: str


class LoginResp(BaseModel):
    token: str
    user: dict


class UserOut(BaseModel):
    id: int
    username: str
    nickname: str | None
    email: str | None
    avatar: str | None
    role: str
    status: int
    created_at: datetime | None

    model_config = {"from_attributes": True}


class UpdateProfileReq(BaseModel):
    nickname: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    avatar: str | None = Field(default=None, max_length=255)


class ChangePasswordReq(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=64)
