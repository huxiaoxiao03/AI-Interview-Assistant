"""OpenAI 兼容客户端工厂：按 model_config_id 缓存，配置更新时失效。"""

from openai import AsyncOpenAI

from app.models.model_config import AiModelConfig

_client_cache: dict[int, AsyncOpenAI] = {}


def get_client(cfg: AiModelConfig) -> AsyncOpenAI:
    cached = _client_cache.get(cfg.id)
    if cached is not None:
        return cached
    client = AsyncOpenAI(
        api_key=cfg.api_key,
        base_url=cfg.base_url.rstrip("/"),
        timeout=cfg.timeout_sec,
        max_retries=1,
    )
    _client_cache[cfg.id] = client
    return client


def invalidate_client(model_id: int) -> None:
    _client_cache.pop(model_id, None)
