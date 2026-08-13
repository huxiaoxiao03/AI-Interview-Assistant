from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin

ROLE_ADMIN = "admin"
ROLE_USER = "user"


class User(Base, TimestampMixin):
    """系统用户（管理员 + 普通用户共用）。"""

    __tablename__ = "sys_user"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, comment="登录名")
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False, comment="bcrypt 哈希")
    nickname: Mapped[str | None] = mapped_column(String(64), comment="昵称")
    email: Mapped[str | None] = mapped_column(String(128), comment="邮箱")
    avatar: Mapped[str | None] = mapped_column(String(255), comment="头像 URL")
    role: Mapped[str] = mapped_column(String(16), default=ROLE_USER, nullable=False, comment="角色 admin/user")
    status: Mapped[int] = mapped_column(default=1, comment="1 启用 / 0 禁用")
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, comment="最近登录时间")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User id={self.id} username={self.username} role={self.role}>"
