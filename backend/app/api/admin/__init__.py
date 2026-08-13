from fastapi import APIRouter

router = APIRouter(prefix="/api/admin", tags=["管理端"])

from app.api.admin import (  # noqa: E402,F401
    ai_logs,
    jobs,
    models,
    prompts,
    questions,
    tool_logs,
    users,
)

router.include_router(users.router)
router.include_router(jobs.router)
router.include_router(questions.router)
router.include_router(models.router)
router.include_router(prompts.router)
router.include_router(ai_logs.router)
router.include_router(tool_logs.router)
