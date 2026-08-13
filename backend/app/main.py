import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.schemas.common import fail

logger = logging.getLogger("interview_assistant")

PREFIX = "/api"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动钩子（预留：预加载默认模型等）
    logger.info("AI 面试训练系统启动")
    yield
    logger.info("AI 面试训练系统关闭")


app = FastAPI(
    title="AI 面试训练系统",
    description="AI 扮演面试官：动态出题、追问、结构化评分、能力雷达 + Tool Calling 双日志",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def register_routers() -> None:
    from app.api import auth
    from app.api import admin
    from app.api import user

    app.include_router(auth.router)
    app.include_router(admin.router)
    app.include_router(user.router)


register_routers()


@app.get("/")
async def root():
    return {"app": "AI 面试训练系统", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "up"}


# ---------- 统一错误响应 ----------

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    status = exc.status_code
    detail = exc.detail if isinstance(exc.detail, str) else "请求错误"
    return JSONResponse(status_code=status, content=fail(detail, code=status))


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    loc = ".".join(str(x) for x in first.get("loc", []))
    msg = f"参数校验失败: {first.get('msg', '')} [{loc}]"
    return JSONResponse(status_code=422, content=fail(msg, code=422))


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("未处理异常: %s", exc)
    return JSONResponse(status_code=500, content=fail(f"服务器内部错误: {exc}", code=500))
