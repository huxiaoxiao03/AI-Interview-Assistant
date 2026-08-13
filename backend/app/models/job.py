from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class Job(Base, TimestampMixin):
    """面试岗位（如：Java 开发、前端开发）。"""

    __tablename__ = "job"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, comment="岗位名")
    description: Mapped[str | None] = mapped_column(Text, comment="岗位描述")
    sort_order: Mapped[int] = mapped_column(default=0, comment="排序")
    status: Mapped[int] = mapped_column(default=1, comment="1 启用 / 0 停用")


class TechDirection(Base, TimestampMixin):
    """技术方向（隶属于岗位，如 Java 下的 Spring 方向）。"""

    __tablename__ = "tech_direction"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键")
    job_id: Mapped[int] = mapped_column(
        ForeignKey("job.id", ondelete="CASCADE"), nullable=False, index=True, comment="所属岗位"
    )
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="方向名")
    description: Mapped[str | None] = mapped_column(Text, comment="方向描述")
    sort_order: Mapped[int] = mapped_column(default=0, comment="排序")
    status: Mapped[int] = mapped_column(default=1, comment="1 启用 / 0 停用")
