from datetime import datetime, timezone


def now_local() -> datetime:
    """本地时间（写入 DATETIME 用）。"""
    return datetime.now()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def truncate(text: str | None, limit: int = 2000) -> str | None:
    """截断长文本用于日志快照。"""
    if not text:
        return text
    return text if len(text) <= limit else text[:limit]
