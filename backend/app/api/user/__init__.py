from fastapi import APIRouter

router = APIRouter(prefix="/api/user", tags=["用户端"])

from app.api.user import plans, stats, training, wrong_questions  # noqa: E402,F401

router.include_router(training.router)
router.include_router(wrong_questions.router)
router.include_router(stats.router)
router.include_router(plans.router)
