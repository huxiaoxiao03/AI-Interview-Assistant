"""ChatService —— 业务方唯一 AI 入口。

核心职责：
1. 解析默认/指定 AI 模型配置，获取缓存的 AsyncOpenAI client
2. 按场景取启用的 Prompt 模板，组装消息
3. Tool Calling 循环：解析 tool_calls → 分发注册表 handler → 回填 tool 消息
4. JSON 强制输出 + 容错解析 + Pydantic 校验失败带错误重问
5. 统一写 AI 调用日志（独立会话，成功/失败都记）与工具调用日志
"""

import json
import logging
import re
import time
from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory
from app.models.logs import AiCallLog, ToolCallLog
from app.models.model_config import AiModelConfig
from app.models.prompt_template import PromptTemplate
from app.services.ai.client import get_client
from app.services.ai.json_utils import extract_json
from app.services.ai.tools import MAX_TOOL_ITERATIONS, ToolContext, tool_registry
from app.utils.time_utils import truncate

logger = logging.getLogger("interview_assistant.ai")

M = TypeVar("M", bound=BaseModel)


class AIError(Exception):
    pass


class AIOutputError(AIError):
    pass


class ToolLoopError(AIError):
    pass


async def get_active_template(db: AsyncSession, scene: str) -> PromptTemplate:
    tpl = await db.scalar(
        select(PromptTemplate)
        .where(PromptTemplate.scene == scene, PromptTemplate.is_active == 1)
        .order_by(PromptTemplate.version.desc())
        .limit(1)
    )
    if not tpl:
        raise AIError(f"场景 {scene} 缺少启用的 Prompt 模板，请到管理端配置")
    return tpl


async def resolve_model(db: AsyncSession, model_config_id: int | None = None) -> AiModelConfig:
    cfg: AiModelConfig | None = None
    if model_config_id:
        cfg = await db.get(AiModelConfig, model_config_id)
        if not cfg:
            raise AIError("模型配置不存在")
    if cfg is None:
        cfg = await db.scalar(
            select(AiModelConfig).where(AiModelConfig.is_default == 1, AiModelConfig.status == 1).limit(1)
        )
    if cfg is None:
        cfg = await db.scalar(select(AiModelConfig).where(AiModelConfig.status == 1).limit(1))
    if cfg is None:
        raise AIError("没有可用的 AI 模型配置，请到管理端添加")
    if cfg.status != 1:
        raise AIError("所选模型已停用")
    return cfg


_PLACEHOLDER_RE = re.compile(r"\{(\w+)\}")


def _safe_format(template: str, variables: dict) -> str:
    """安全占位符替换：只替换 {name}，缺失的填空，不会因 KeyError 崩溃。"""
    if not template:
        return ""

    def _repl(m: re.Match) -> str:
        key = m.group(1)
        return str(variables.get(key, ""))

    return _PLACEHOLDER_RE.sub(_repl, template)


def build_messages(template: PromptTemplate, **variables: str) -> list[dict]:
    """由模板 + 占位符组装 OpenAI 消息。"""
    user = _safe_format(template.user_template, variables) if template.user_template else ""
    return [
        {"role": "system", "content": template.system_prompt or ""},
        {"role": "user", "content": user},
    ]


class ChatService:
    def __init__(self, db: AsyncSession):
        self.db = db  # 业务会话（工具 handler 用）

    # ---------- 对外入口 ----------

    async def chat(
        self,
        messages: list[dict] | None = None,
        *,
        scene: str,
        user_id: int | None = None,
        session_id: int | None = None,
        model_config_id: int | None = None,
        template: PromptTemplate | None = None,
        template_vars: dict | None = None,
        tools: list[dict] | None = None,
        force_json: bool = True,
        result_model: type[BaseModel] | None = None,
        max_retries: int = 2,
    ) -> str | BaseModel:
        cfg = await resolve_model(self.db, model_config_id)
        if template is None:
            template = await get_active_template(self.db, scene)

        tool_records: list[dict] = []
        t0 = time.perf_counter()

        try:
            if messages is None:
                messages = build_messages(template, **(template_vars or {}))
        except Exception as exc:  # noqa: BLE001 —— 消息构建失败也要记录
            logger.warning("Prompt 消息构建失败 scene=%s err=%s", scene, exc)
            raise AIError(f"Prompt 模板占位符配置有误: {exc}") from exc

        metrics = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "has_tool_calls": 0,
            "success": True,
            "error_message": None,
            "response_snapshot": None,
            "request_snapshot": truncate(json.dumps(messages, ensure_ascii=False), 2000),
        }

        try:
            if result_model is not None:
                result = await self._chat_with_retry(
                    cfg, messages, scene, tools, force_json, result_model,
                    metrics, tool_records, user_id, session_id, max_retries,
                )
            else:
                content = await self._run_loop(
                    cfg, messages, scene, tools, force_json, metrics, tool_records, user_id, session_id
                )
                result = content
            metrics["response_snapshot"] = truncate(str(metrics.get("response_snapshot") or result), 2000)
        except Exception as exc:  # noqa: BLE001 —— 统一记失败日志后向上抛
            metrics["success"] = False
            metrics["error_message"] = str(exc)
            logger.warning("AI 调用失败 scene=%s err=%s", scene, exc)
            await self._flush_logs(cfg, scene, metrics, tool_records, user_id, session_id, t0)
            raise
        else:
            await self._flush_logs(cfg, scene, metrics, tool_records, user_id, session_id, t0)
            return result

    # ---------- 带重试的 JSON 结构化输出 ----------

    async def _chat_with_retry(
        self,
        cfg: AiModelConfig,
        messages: list[dict],
        scene: str,
        tools: list[dict] | None,
        force_json: bool,
        result_model: type[BaseModel],
        metrics: dict,
        tool_records: list[dict],
        user_id: int | None,
        session_id: int | None,
        max_retries: int,
    ) -> BaseModel:
        attempts = 0
        while True:
            content = await self._run_loop(
                cfg, messages, scene, tools, force_json, metrics, tool_records, user_id, session_id
            )
            metrics["response_snapshot"] = truncate(content, 2000)
            try:
                data = extract_json(content)
                if isinstance(result_model, type) and issubclass(result_model, BaseModel):
                    return result_model.model_validate(data)
                return data  # type: ignore[return-value]
            except Exception as exc:
                attempts += 1
                if attempts > max_retries:
                    raise AIOutputError(
                        f"模型输出不符合 {result_model.__name__ if isinstance(result_model, type) else 'JSON'} 格式: {exc}"
                    ) from exc
                # 追加 assistant 坏输出 + 纠正指令，让模型重试
                messages.append({"role": "assistant", "content": content or ""})
                messages.append(
                    {
                        "role": "user",
                        "content": f"你上一次的输出无法解析为要求的 JSON 结构：{exc}。"
                        f"请重新严格按 JSON schema 输出，不要输出任何解释或代码块。",
                    }
                )

    # ---------- Tool Calling 循环 ----------

    async def _run_loop(
        self,
        cfg: AiModelConfig,
        messages: list[dict],
        scene: str,
        tools: list[dict] | None,
        force_json: bool,
        metrics: dict,
        tool_records: list[dict],
        user_id: int | None,
        session_id: int | None,
    ) -> str:
        client = get_client(cfg)
        ctx = ToolContext(db=self.db, user_id=user_id, session_id=session_id)

        for _ in range(MAX_TOOL_ITERATIONS):
            kwargs: dict = {
                "model": cfg.model_name,
                "messages": messages,
                "max_tokens": cfg.max_tokens,
                "temperature": float(cfg.temperature),
            }
            if tools:
                kwargs["tools"] = tools
            if force_json and not tools:
                kwargs["response_format"] = {"type": "json_object"}

            resp = await client.chat.completions.create(**kwargs)

            if resp.usage:
                metrics["prompt_tokens"] += resp.usage.prompt_tokens or 0
                metrics["completion_tokens"] += resp.usage.completion_tokens or 0

            msg = resp.choices[0].message if resp.choices else None
            if msg is None:
                raise AIError("模型无返回内容")

            if msg.tool_calls:
                metrics["has_tool_calls"] = 1
                assistant_msg = {
                    "role": "assistant",
                    "content": msg.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                        }
                        for tc in msg.tool_calls
                    ],
                }
                messages.append(assistant_msg)
                for tc in msg.tool_calls:
                    result_text, success, err, latency = await self._dispatch_tool(tc, ctx)
                    tool_records.append(
                        {
                            "tool_name": tc.function.name,
                            "arguments": tc.function.arguments,
                            "result": truncate(result_text, 4000),
                            "success": success,
                            "error_message": err,
                            "latency_ms": latency,
                        }
                    )
                    messages.append(
                        {"role": "tool", "tool_call_id": tc.id, "content": truncate(result_text, 4000)}
                    )
                continue

            return msg.content or ""

        raise ToolLoopError(f"工具调用循环超过最大次数({MAX_TOOL_ITERATIONS})")

    async def _dispatch_tool(self, tc, ctx: ToolContext) -> tuple[str, bool, str | None, int]:
        handler = tool_registry.get(tc.function.name)
        if handler is None:
            return f"未注册的工具: {tc.function.name}", False, "unknown tool", 0
        try:
            args = json.loads(tc.function.arguments or "{}")
        except json.JSONDecodeError as exc:
            return f"工具参数解析失败: {exc}", False, str(exc), 0
        t0 = time.perf_counter()
        try:
            result = await handler(args, ctx)
            latency = int((time.perf_counter() - t0) * 1000)
            return result, True, None, latency
        except Exception as exc:  # noqa: BLE001
            latency = int((time.perf_counter() - t0) * 1000)
            logger.warning("工具执行失败 %s: %s", tc.function.name, exc)
            return f"工具执行失败: {exc}", False, str(exc), latency

    # ---------- 双日志落库（独立会话，不污染业务事务） ----------

    async def _flush_logs(
        self,
        cfg: AiModelConfig,
        scene: str,
        metrics: dict,
        tool_records: list[dict],
        user_id: int | None,
        session_id: int | None,
        t0: float,
    ) -> None:
        latency = int((time.perf_counter() - t0) * 1000)
        try:
            async with async_session_factory() as log_db:
                ai_log = AiCallLog(
                    user_id=user_id,
                    session_id=session_id,
                    model_config_id=cfg.id,
                    model_name=cfg.model_name,
                    scene=scene,
                    prompt_tokens=metrics["prompt_tokens"],
                    completion_tokens=metrics["completion_tokens"],
                    total_tokens=metrics["prompt_tokens"] + metrics["completion_tokens"],
                    latency_ms=latency,
                    success=1 if metrics["success"] else 0,
                    error_message=metrics["error_message"],
                    request_snapshot=metrics["request_snapshot"],
                    response_snapshot=metrics["response_snapshot"],
                    has_tool_calls=metrics["has_tool_calls"],
                )
                log_db.add(ai_log)
                await log_db.flush()
                for rec in tool_records:
                    log_db.add(
                        ToolCallLog(
                            user_id=user_id,
                            session_id=session_id,
                            ai_call_log_id=ai_log.id,
                            tool_name=rec["tool_name"],
                            arguments=rec["arguments"],
                            result=rec["result"],
                            success=rec["success"],
                            error_message=rec["error_message"],
                            latency_ms=rec["latency_ms"],
                        )
                    )
                await log_db.commit()
        except Exception as exc:  # noqa: BLE001
            logger.warning("AI 日志落库失败: %s", exc)
