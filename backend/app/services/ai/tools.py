"""Tool Calling 落地：
- 手工组装 OpenAI 兼容 tools JSON
- @tool_registry.register 声明业务工具
- 分发：解析 tool_calls → 执行 handler → 回填 role=tool 消息

每个工具执行由 ChatService 记录 tool_call_log。
"""

import json
from dataclasses import dataclass
from typing import Any, Callable, Coroutine

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning_plan import LearningPlan
from app.models.question import Question

MAX_TOOL_ITERATIONS = 8


@dataclass
class ToolContext:
    db: AsyncSession
    user_id: int | None = None
    session_id: int | None = None


ToolHandler = Callable[[dict, ToolContext], Coroutine[Any, Any, str]]


class ToolRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, ToolHandler] = {}
        self._tools_json: list[dict] = []

    def register(self, name: str, description: str, parameters: dict) -> Callable[[ToolHandler], ToolHandler]:
        def decorator(fn: ToolHandler) -> ToolHandler:
            self._handlers[name] = fn
            self._tools_json.append(
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": description,
                        "parameters": parameters,
                    },
                }
            )
            return fn

        return decorator

    def get(self, name: str) -> ToolHandler | None:
        return self._handlers.get(name)

    def tools(self) -> list[dict]:
        return list(self._tools_json)


tool_registry = ToolRegistry()


# ---------- 工具定义 ----------

@tool_registry.register(
    "query_question_bank",
    "按关键词/方向/难度检索题库，用于出题前查重或补充面试上下文。返回 JSON 数组。",
    {
        "type": "object",
        "properties": {
            "keyword": {"type": "string", "description": "检索关键词"},
            "jobId": {"type": "integer", "description": "岗位 ID"},
            "directionId": {"type": "integer", "description": "技术方向 ID"},
            "difficulty": {"type": "integer", "description": "难度 1/2/3"},
            "limit": {"type": "integer", "description": "返回条数", "default": 5},
        },
        "required": [],
    },
)
async def _query_question_bank(args: dict, ctx: ToolContext) -> str:
    from sqlalchemy import select

    stmt = select(Question).where(Question.status == 1)
    if args.get("keyword"):
        stmt = stmt.where(Question.title.like(f"%{args['keyword']}%"))
    if args.get("directionId"):
        stmt = stmt.where(Question.direction_id == args["directionId"])
    if args.get("difficulty"):
        stmt = stmt.where(Question.difficulty == args["difficulty"])
    limit = min(int(args.get("limit") or 5), 20)
    rows = await ctx.db.scalars(stmt.order_by(Question.id.desc()).limit(limit))
    items = [
        {"id": q.id, "title": q.title, "difficulty": q.difficulty, "type": q.type}
        for q in rows
    ]
    return json.dumps(items, ensure_ascii=False)


@tool_registry.register(
    "save_learning_plan",
    "把模型生成的学习计划保存到用户的学习计划列表中。返回保存结果。",
    {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "计划标题"},
            "content": {"type": "string", "description": "计划内容(markdown 或 JSON)"},
        },
        "required": ["title", "content"],
    },
)
async def _save_learning_plan(args: dict, ctx: ToolContext) -> str:
    if not ctx.user_id:
        return "保存失败：缺少用户上下文"
    plan = LearningPlan(
        user_id=ctx.user_id,
        session_id=ctx.session_id,
        title=str(args.get("title") or "学习计划"),
        content=str(args.get("content") or ""),
    )
    ctx.db.add(plan)
    await ctx.db.flush()
    return json.dumps({"id": plan.id, "title": plan.title}, ensure_ascii=False)
