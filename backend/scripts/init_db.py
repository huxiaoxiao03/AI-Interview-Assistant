"""初始化数据库：建库（如不存在）+ 执行 alembic 迁移。

用法：python scripts/init_db.py
依赖：已安装 requirements.txt，.env 配置了数据库连接。
"""
import os
import sys
from pathlib import Path

# 允许从 backend 目录直接运行
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pymysql  # noqa: E402

from app.config import settings  # noqa: E402


def create_database() -> None:
    conn = pymysql.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{settings.DB_NAME}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
            )
            print(f"[ok] 数据库 {settings.DB_NAME} 就绪")
    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
    from alembic import command
    from alembic.config import Config

    cfg = Config(os.path.join(Path(__file__).resolve().parent.parent, "alembic.ini"))
    command.upgrade(cfg, "head")
    print("[ok] 迁移完成")
